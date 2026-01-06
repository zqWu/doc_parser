import math
from typing import List

from logger import get_logger
from .data_models import PageElement, BaseProcessor, LayoutElement
from .element_priority import DocLayNetElementScorer
from .utils import intersection_area, area_bbox

logger = get_logger(__name__)


class DebugDropLabel(BaseProcessor):
    """drop 某个 label的bbox, 目前用于 debug """

    def __init__(self, label):
        super().__init__()
        self.label = label

    def process(self, pe: PageElement) -> None:
        to_drop = []
        for idx in pe.ele_candidate:
            if pe.raw_input[idx].label == self.label:
                to_drop.append(idx)
        for idx in to_drop:
            pe.ele_candidate.remove(idx)
            print(f"drop idx={idx}, because label={self.label}")
            pe.ele_drop.append(idx)


class BboxCoordinateAlign(BaseProcessor):
    """ 把浮点坐标转换为整数坐标 """

    def process(self, pe: PageElement) -> None:
        for ele in pe.raw_input:
            bbox = ele.bbox
            left, top = math.floor(bbox[0]), math.floor(bbox[1])
            right, bottom = math.ceil(bbox[2]), math.ceil(bbox[3])
            ele.bbox = [left, top, right, bottom]


class AdjustTextBbox(BaseProcessor):
    """ 稍微扩大文本范围, 这个是因为 OCR文本识别会丢失边缘信息
    这个现象非常明显
    解决办法: 对于 text 类型的 node, 进行 扩张, 直到遇到其他 node 的边界
    """
    d_left_max = 3
    d_top_max = 3
    d_right_max = 3
    d_bottom_max = 3

    filtered_labels = ["Caption",
                       "Footnote",
                       "List-item",
                       # "Page-footer",
                       # "Page-header",
                       "Section-header",
                       "Text",
                       "Title",
                       ]

    def process(self, pe: PageElement) -> None:
        all_ele_bbox = [pe.raw_input[idx].bbox for idx in pe.ele_keep]

        # 找到所有的 txt_ele
        txt_ele: List[LayoutElement] = []
        for idx in pe.ele_keep:
            ele: LayoutElement = pe.raw_input[idx]
            if ele.label in self.filtered_labels:
                txt_ele.append(ele)

        for a_txt_ele in txt_ele:
            bbox = a_txt_ele.bbox
            left, top, right, bottom = bbox
            # 找到每个 txt_node 可以扩张的范围
            adj_left, adj_top, adj_right, adj_btm = 0, 0, 1e6, 1e6

            for o_bbox in all_ele_bbox:
                if adj_left < o_bbox[2] < left:
                    adj_left = o_bbox[2]
                if adj_top < o_bbox[3] < top:
                    adj_top = o_bbox[3]
                if adj_right > o_bbox[0] > right:
                    adj_right = o_bbox[0]
                if adj_btm > o_bbox[1] > bottom:
                    adj_btm = o_bbox[1]

            # 进行 范围扩张
            d_left = min(left - adj_left, self.d_left_max)
            d_top = min(top - adj_top, self.d_top_max)
            d_right = min(adj_right - right, self.d_right_max)
            d_btm = min(adj_btm - bottom, self.d_right_max)
            a_txt_ele.bbox = [left - d_left, top - d_top, right + d_right, bottom + d_btm]


class NonOverlapSelector(BaseProcessor):
    """ 如果 bbox与其他的都没有交集, 则放入keep"""

    def process(self, pe: PageElement) -> None:
        set_all = set(pe.ele_candidate + pe.ele_keep)
        selected_idx = []
        for idx in pe.ele_candidate:
            curr_bbox = pe.raw_input[idx].bbox
            curr_bbox_no_intersect = True
            other_bbox_index = set_all.copy()
            other_bbox_index.remove(idx)
            for o_idx in other_bbox_index:
                o_bbox = pe.raw_input[o_idx].bbox
                _, _, ds = intersection_area(curr_bbox, o_bbox)
                if ds > 0:
                    curr_bbox_no_intersect = False
                    continue
            if curr_bbox_no_intersect:
                self.append_info(pe, idx, "bbox_keep: non_overlap")
                selected_idx.append(idx)
        for idx in selected_idx:
            pe.ele_keep.append(idx)
            pe.ele_candidate.remove(idx)


class DropLowCredential(BaseProcessor):
    """丢掉低分的 page_element."""

    def __init__(self, min_score):
        super().__init__()
        self.min_score = min_score

    def process(self, pe: PageElement) -> None:
        selected_idx = []
        for idx in pe.ele_candidate:
            _element = pe.raw_input[idx]
            _score = _element.score
            if _score < self.min_score:
                self.append_info(pe, idx, f"bbox_drop: low_credential {_score} < {self.min_score}")
                selected_idx.append(idx)
        for idx in selected_idx:
            pe.ele_candidate.remove(idx)
            print(f"drop idx={idx}, because score<min_score={self.min_score}")
            pe.ele_drop.append(idx)


class AdjustListItemScore(BaseProcessor):
    """
    list特征:
        多个一起出现
        扁平结构

    如果 多个 list-item在一起, 则这些 list-item score会相应增加
    如果 list-item 高度过大, 则降低评分
    相邻: 2个 list-item 如果 稍微调整后 相交, 即认为相邻
    单个 list-item TODO 不做修改(不可删除, 因为可能在 分页处)
    """
    label_list_item = "List-item"
    max_list_item_with = 20
    adjacent_dx = 0
    adjacent_dy = 3
    single_item_score = -0.1

    def is_adjacent_list_item(self, bbox1, bbox2):
        # 检测其他的 bbox 是否与此 bbox 相邻, 使用稍微扩大的检测框
        dh = bbox1[3] - bbox1[1]
        dx = 0
        large_bbox = [bbox1[0] - dx, bbox1[1] - dh, bbox1[2] + dx, bbox1[3] + dh]
        _, _, ds = intersection_area(large_bbox, bbox2)
        return ds > 0

    def is_bbox_adjacent_group(self, bbox1, group2) -> bool:
        """ 检测2个 group (idx of list-item) 中 是否相邻
        :return
            True: bbox1 扁平(通过 height判断) 且距离 group2中的任意一个 bbox 较近
        """
        h_bbox1 = bbox1[3] - bbox1[1]
        if h_bbox1 > self.max_list_item_with:
            return False
        for bbox2 in group2:
            is_adjacent = self.is_adjacent_list_item(bbox1, bbox2)
            if is_adjacent > 0:
                return True
        return False

    def adjust_group_score(self, pe: PageElement, group):
        """根据group调整分数.
        如果 group内2个或以上 list-item, 则抬高评分, 否则降低
        """

        def group_score_formula(_group):
            if len(_group) < 2:
                return self.single_item_score
            base_score = (len(_group) - 1) * 0.1
            base_score = min(base_score, 0.5)
            return base_score

        adjust_score = group_score_formula(group)
        for bbox in group:
            idx = self.find_index_of_bbox(pe, bbox)
            pe.raw_input[idx].score += adjust_score

    def process(self, pe: PageElement) -> None:
        idx_list_item = self.filter_element_by_label(pe, self.label_list_item, pe.ele_candidate)
        list_bbox = [pe.raw_input[idx].bbox for idx in idx_list_item]
        sort_by_y0 = sorted(list_bbox, key=lambda _bbox: _bbox[1])

        grouped_item = []  # 相邻的 list-item 组成 group. 可能有 0-N个 group
        for _bbox in sort_by_y0:
            in_old_group = False
            for _group in grouped_item:
                if self.is_bbox_adjacent_group(_bbox, _group):
                    _group.append(_bbox)
                    in_old_group = True
                    break
            if not in_old_group:
                new_group = [_bbox]
                grouped_item.append(new_group)

        for group in grouped_item:
            if len(group) == 0:
                raise "BUG!"
            if len(group) >= 1:  # 这个是 单独的 list-item
                self.adjust_group_score(pe, group)


class AdjustPictureBbox(BaseProcessor):
    """
    原因: picture 边缘会包括其他组件. 模型 bbox
    更主要的原因是: bbox不准确, 模型训练不够
    处理: 在 picture 的 【下边缘】如果出现其他 label 的 bbox, 则对 picture的bbox进行调整
    """
    ratio_inner_bbox = 0.5  # 该组件面积/pic面积 最大值, 超过这个表示过大
    vertical_in = 0.75  # 该组件h / 共同高度
    ration_area_in = 0.75 * 0.75  # 该组件面积/共同面积of(组件,pic), 过小则表示不能够包含

    # bottom_labels = ["Table", "Caption"]  # 该组件的 label范围

    def process(self, pe: PageElement) -> None:
        pic_idx = [idx for idx in pe.ele_keep if pe.raw_input[idx].label == "Picture"]
        pic_ele = [pe.raw_input[idx] for idx in pic_idx]
        for idx, pic in zip(pic_idx, pic_ele):

            pic_bbox = pic.bbox
            area_pic_bbox = (pic_bbox[3] - pic_bbox[1]) * (pic_bbox[2] - pic_bbox[0])
            bbox_in_pic = []  # 该pic 底部的其他组件, 可能有多个
            # [1068, 888, 1516, 1401]
            for o_idx in pe.ele_keep:
                if idx == o_idx:
                    continue
                # if pe.raw_input[o_idx].label not in self.bottom_labels:
                #    continue

                o_bbox = pe.raw_input[o_idx].bbox
                area_o_bbox = (o_bbox[3] - o_bbox[1]) * (o_bbox[2] - o_bbox[0])
                if area_o_bbox > area_pic_bbox * self.ratio_inner_bbox:
                    continue
                dx, dy, ds = intersection_area(pic_bbox, o_bbox)
                # y方向重合很大
                if dy / (o_bbox[3] - o_bbox[1]) < self.vertical_in:
                    continue
                # 面积重合很大
                if ds < area_o_bbox * self.ration_area_in:
                    continue

                bbox_in_pic.append(o_bbox)

            if len(bbox_in_pic) > 0:
                for _bbox in bbox_in_pic:
                    """pic_bbox把 _bbox 裁切后, 留下2个 bbox, 选择较大的那个留下"""
                    new_pic_bbox_1 = [pic_bbox[0], _bbox[3], pic_bbox[2], pic_bbox[3]]
                    new_pic_bbox_2 = [pic_bbox[0], pic_bbox[1], pic_bbox[2], _bbox[1]]
                    height1 = new_pic_bbox_1[3] - new_pic_bbox_1[1]
                    height2 = new_pic_bbox_2[3] - new_pic_bbox_2[1]
                    new_pic_bbox = new_pic_bbox_1 if height1 > height2 else new_pic_bbox_2
                    pe.raw_input[idx].bbox = new_pic_bbox


class DebugSelectorNoProcess(BaseProcessor):
    """这个processor 仅用于测试, 不进行任何处理"""

    def process(self, pe: PageElement) -> None:
        # 这段代码 捕获 特定的 bbox, 用于 debug
        target_label = 'Picture'
        approx_bbox = [140, 510, 620, 960]

        filtered_idx = self.filter_element_by_label(pe, target_label, pe.ele_candidate)
        filtered_ele = [pe.raw_input[_id] for _id in filtered_idx]

        for ele, idx in zip(filtered_ele, filtered_idx):
            s1 = (approx_bbox[3] - approx_bbox[1]) * (approx_bbox[2] - approx_bbox[0])
            s2 = (ele.bbox[3] - ele.bbox[1]) * (ele.bbox[2] - ele.bbox[0])
            _, _, ds = intersection_area(ele.bbox, approx_bbox)
            iou = ds / (s1 + s2 - ds)
            if iou > 0.5:
                print(f'found, idx={idx}, label={target_label}, bbox={ele.bbox}')


class DocLayNetScoredSelector(BaseProcessor):
    """
    目前是 doclaynet 标签
    1. 计算 priority, 按照 priority 依次处理各个 bbox
    2. 处理时, 如果 bbox 与 已有的 ele_keep 不显著相交, 则接受此bbox, 否则拒绝
    """
    notable_x_overlap = 5
    notable_y_overlap = 5
    notable_s_overlap = {"default": 0.1, "Picture": 0.2}

    def process(self, pe: PageElement) -> None:
        scorer = DocLayNetElementScorer(pe)  # 打分器

        # 对每个 page_element 进行 priority 计算, 并按照 priority 排序
        idx_and_priority = {}
        for idx in pe.ele_candidate:
            _element = pe.raw_input[idx]
            idx_and_priority[idx] = scorer.score(_element)
        high_to_low_priority = sorted(idx_and_priority.items(), key=lambda item: item[1], reverse=True)

        for (idx, priority) in high_to_low_priority:
            _element = pe.raw_input[idx]
            pe.ele_candidate.remove(idx)
            ds_ratio = self.notable_s_overlap.get(_element.label)
            ds_ratio = ds_ratio if ds_ratio is not None else self.notable_s_overlap.get("default")

            # 计算 _element 与 ele_keep之间的相交情况, 并进行处理。
            # 这里不用 IoU算法, 因为模型不准, 而且不应当有重合(vs一般识别允许重合)
            s_bbox = area_bbox(_element.bbox)
            total_ds = 0
            overlap_keep = False
            for keep_idx in pe.ele_keep:
                _keep_ele = pe.raw_input[keep_idx]
                s_keep_bbox = area_bbox(_keep_ele.bbox)
                dx, dy, ds = intersection_area(_element.bbox, _keep_ele.bbox)
                if ds / s_keep_bbox > 0.2 and (_keep_ele.label != 'Picture' and _element.label != 'Picture'):
                    overlap_keep = True  # _element 已经显著覆盖 已 keep的bbox
                    break
                dx_dy_notable = (dx > self.notable_x_overlap) and (dy > self.notable_y_overlap)
                if dx_dy_notable:
                    total_ds += ds
            intersection_notable = (total_ds / s_bbox) > ds_ratio

            if not overlap_keep and not intersection_notable:
                logger.debug(f"添加 bbox={_element.bbox}, priority={priority:.2f},idx={idx}, label={_element.label}")
                self.append_info(pe, idx, f"bbox_keep: priority={priority}")
                pe.ele_keep.append(idx)
            else:
                logger.debug(f"丢弃 bbox={_element.bbox}, priority={priority:.2f}, idx={idx}, label={_element.label}")
                self.append_info(pe, idx, f"bbox_drop: priority={priority}, suppressed")
                pe.ele_drop.append(idx)


class RemoveElementInTable(BaseProcessor):
    """移除 table中的子元素"""
    capture_label = "Table"

    def process(self, pe: PageElement) -> None:
        # step1: 找出 table 和 other
        table_ele = []
        other_ele = []
        other_ele_id = []
        for keep_id in pe.ele_keep:
            layout_ele = pe.raw_input[keep_id]
            if layout_ele.label == self.capture_label:
                table_ele.append(layout_ele)
            else:
                other_ele.append(layout_ele)
                other_ele_id.append(keep_id)

        # step2: 如果 other位于 table内, 则准备去除
        to_remove_id = []
        for ele, ele_id in zip(other_ele, other_ele_id):
            bbox_ele = ele.bbox
            s_bbox_ele = (bbox_ele[3] - bbox_ele[1]) * (bbox_ele[2] - bbox_ele[0])
            for a_table_ele in table_ele:
                bbox_table = a_table_ele.bbox
                _, _, ds = intersection_area(bbox_table, bbox_ele)
                if ds == s_bbox_ele:
                    to_remove_id.append(ele_id)

        # step3: 去除操作
        for idx in to_remove_id:
            logger.debug(f"bbox_drop: RemoveElementInTable idx={idx}")
            pe.ele_keep.remove(idx)
            pe.ele_drop.append(idx)
