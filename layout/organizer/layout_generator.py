import math
from dataclasses import dataclass
from typing import List, Union, Optional
from logger import get_logger
from .data_models import (
    BaseProcessor,
    PageElement,
    LayoutElement,
    TreeNodeType,
    TreeNode
)
from .utils import (
    grid_statistics,
    longest_zero_sublist,
    zero_sublist,
    find_index_of_bbox,
    intersection_area,
)

doclaynet_labels_to_tree_node_type = {
    "Caption": TreeNodeType.caption,
    "Footnote": TreeNodeType.reference,
    "Formula": TreeNodeType.formula,
    "List-item": TreeNodeType.list,
    "Page-footer": TreeNodeType.footer,
    "Page-header": TreeNodeType.header,
    "Picture": TreeNodeType.image,
    "Section-header": TreeNodeType.title2,
    "Table": TreeNodeType.table,
    "Text": TreeNodeType.paragraph,
    "Title": TreeNodeType.title1,
}

logger = get_logger(__name__)


class LayoutGeneratorInit(BaseProcessor):
    def process(self, pe: PageElement) -> None:
        pe.layout_ele = pe.ele_keep.copy()


class HeaderFooterProcessor(BaseProcessor):
    """仅处理 header footer节点.
    这2个label, 其语义特征明显优先于空间布局特征
    """

    @staticmethod
    def _nodes_left_to_right(_elements: List[LayoutElement], _node_type: TreeNodeType):
        """多个 header | footer 的情况下, 按照 x0 坐标进行排序"""
        _elements = sorted(_elements, key=lambda _ele: _ele.bbox[0])
        first_node, next_node = None, None
        for ele in _elements:
            node = TreeNode(_node_type, ele)
            if not first_node:
                first_node, next_node = node, node
            else:
                next_node.right = node
                next_node = node
        return first_node

    def _process_header_or_footer(self, pe: PageElement, process_label):
        node_type = doclaynet_labels_to_tree_node_type.get(process_label)
        target_ele = []
        target_ele_idx = []

        for idx in pe.layout_ele:
            _ele: LayoutElement = pe.raw_input[idx]
            if _ele.label == process_label:
                target_ele_idx.append(idx)
                target_ele.append(_ele)
        #
        if len(target_ele_idx) > 0:
            for idx in target_ele_idx:
                pe.layout_ele.remove(idx)
            if node_type == TreeNodeType.header:
                pe.layout_tree.header = self._nodes_left_to_right(target_ele, node_type)
            elif node_type == TreeNodeType.footer:
                pe.layout_tree.footer = self._nodes_left_to_right(target_ele, node_type)
            else:
                raise f"这个方法目前仅处理 header/footer"

    def process(self, pe: PageElement) -> None:
        self._process_header_or_footer(pe, "Page-footer")
        self._process_header_or_footer(pe, "Page-header")


@dataclass
class SplitTree:
    split_type: str  # left_to_right, top_to_bottom, none
    split_value: Optional[Union[int, float]]
    total_ele: List
    high_child: Optional["SplitTree"]
    low_child: Optional["SplitTree"]

    def __init__(self, split_type, split_value, total_ele, high_child, low_child):
        self.split_type = split_type
        self.split_value = split_value
        self.total_ele = total_ele
        self.high_child = high_child
        self.low_child = low_child

    @staticmethod
    def leaf(total_ele):
        return SplitTree("none", None, total_ele, None, None)

    @staticmethod
    def left_to_right(left: "SplitTree", right: "SplitTree", split_value):
        total_ele = left.total_ele + right.total_ele
        return SplitTree("left_to_right", split_value, total_ele, high_child=left, low_child=right)

    @staticmethod
    def top_to_bottom(top: "SplitTree", bottom: "SplitTree", split_value):
        total_ele = top.total_ele + bottom.total_ele
        return SplitTree("top_to_bottom", split_value, total_ele, top, bottom)


class BboxSpatialReorder:
    """通过空间特征, 分析 layout, 并进行一维有序化"""
    __version__ = "v2"
    left_right_split_min_stride_cnt = 1  # 左右分割时, 左右最小间隔 stride 的数量
    left_right_split_min_ratio = 0.2  # 左右分割时, 左右最小宽度比, 低于这个比例无法左右分割

    top_bottom_split_min_stride_cnt = 1  # 上下分割时, 上下最小间隔 stride 数量
    top_bottom_split_width_ratio = 5  # 上下分割时, 显著分割比例 = 最宽间隙 / 首个间隙, 如果存在, 则使用显著分割, 否则首个分割

    same_top_delta = 3  # 如果 top差 在这个范围, 则认为处于同一个 top

    def __init__(self, x_stride=5, y_stride=5):
        super().__init__()
        self.x_stride = x_stride  # x方向的步长
        self.y_stride = y_stride  # y方向的步长

    def _is_split_left_right(self, left_grid_cnt, blank_grid_cnt, right_grid_cnt):
        """是否 左右 分割的判断逻辑"""
        should_split = False
        small_cnt = min(left_grid_cnt, right_grid_cnt)
        large_cnt = max(left_grid_cnt, right_grid_cnt)
        if (small_cnt >= 1
                and large_cnt >= 1
                and blank_grid_cnt >= self.left_right_split_min_stride_cnt
                and small_cnt / large_cnt > self.left_right_split_min_ratio):
            should_split = True
        return should_split

    def _is_split_top_bottom(self, top_grid_cnt, blank_grid_cnt, bottom_grid_cnt):
        """是否 上下 分割的判断逻辑"""
        should_split = False
        small_cnt = min(top_grid_cnt, bottom_grid_cnt)
        large_cnt = max(top_grid_cnt, bottom_grid_cnt)
        if (small_cnt >= 1
                and large_cnt >= 1
                and blank_grid_cnt >= self.top_bottom_split_min_stride_cnt):
            should_split = True
        return should_split

    def _try_split_left_right(self, list_bbox, x_grid, x_min) -> (bool, list, list, float):
        """ 左右split时, 按照 最大间距进行 split
        返回值说明
        bool: 是否 split
        list: split=True时, left list part
        list: split=True时, right list part
        float: split=True时, x=x0
        """
        g_idx_begin, g_idx_end, g_max_len = longest_zero_sublist(x_grid)
        if g_max_len <= 0:
            return False, None, None, None

        left_grid_cnt = g_idx_begin + 1
        right_grid_cnt = len(x_grid) - g_idx_end
        blank_grid_cnt = g_idx_end - g_idx_begin

        split_left_right = self._is_split_left_right(left_grid_cnt, blank_grid_cnt, right_grid_cnt)
        if not split_left_right:
            return False, None, None, None

        split_x = x_min + (g_idx_begin + 1) * self.x_stride
        left_bbox, right_bbox = [], []
        for bbox in list_bbox:
            if bbox[2] < split_x:
                left_bbox.append(bbox)
            elif bbox[0] >= split_x:
                right_bbox.append(bbox)
            else:
                raise "代码错误, bbox一定会在 left/right中"
        return True, left_bbox, right_bbox, split_x

    def _try_split_top_bottom(self, list_bbox, y_grid, y_min):
        """ 上下 split时, 并非按照最大间距进行 split
        返回值说明
        bool: 是否 split
        list: split=True时, top list part
        list: split=True时, bottom list part
        float: split=True时, y=y0
        """
        list_zeros = zero_sublist(y_grid)
        if len(list_zeros) == 0:
            return False, None, None, None
        # 从 多个 list_zeros 分割中, 找到一个分割方式
        # 候选分割: 最上面一个分割 or 间距最大的一个

        top_most = 1e6
        wide_most = 0
        grid_top = None
        grid_wide = None

        for idx_begin, idx_end in list_zeros:
            if idx_begin < top_most:
                top_most = idx_begin
                grid_top = (idx_begin, idx_end)
            width = idx_end - idx_begin
            if width > wide_most:
                wide_most = width
                grid_wide = (idx_begin, idx_end)

        # 如果 top间距 显著小于 最宽间距, 则采用最宽间距做分割
        g_idx_begin, g_idx_end = grid_top
        if (grid_top[1] - grid_top[0]) * self.top_bottom_split_width_ratio < (grid_wide[1] - grid_wide[0]):
            g_idx_begin, g_idx_end = grid_wide

        top_grid_cnt = g_idx_begin + 1
        bottom_grid_cnt = len(y_grid) - g_idx_end
        blank_grid_cnt = g_idx_end - g_idx_begin
        split_top_bottom = self._is_split_top_bottom(top_grid_cnt, blank_grid_cnt, bottom_grid_cnt)
        if not split_top_bottom:
            return False, None, None, None

        split_y = y_min + (g_idx_begin + 1) * self.y_stride
        top_bbox, bottom_bbox = [], []
        for bbox in list_bbox:
            if bbox[3] < split_y:
                top_bbox.append(bbox)
            elif bbox[1] >= split_y:
                bottom_bbox.append(bbox)
            else:
                raise "代码错误, bbox一定会在 top/bottom 中"
        return True, top_bbox, bottom_bbox, split_y

    def _sort_by_y0(self, list_bbox):
        """一些列的 bbox, 按照 top 方向进行排列
        需要考虑 一些误差
        """
        x1 = sorted(list_bbox, key=lambda box: box[1])
        result = []
        pre_top = -self.same_top_delta
        same_top_list = []
        for bbox in x1:
            if bbox[1] < pre_top + self.same_top_delta:
                # top 差个很小的值, 仍然在同一组
                same_top_list.append(bbox)
            else:
                # 结束上一组
                x2 = sorted(same_top_list, key=lambda box: box[0])
                result.extend(x2)
                # 开启下一组
                same_top_list = [bbox]
                pre_top = bbox[1]
        # last group
        x2 = sorted(same_top_list, key=lambda box: box[0])
        result.extend(x2)
        return result

    def split(self, list_bbox, line_collector: List) -> list:
        if len(list_bbox) <= 2:
            return self._sort_by_y0(list_bbox)
        x_min, y_min, x_grid, y_grid, x_max, y_max = grid_statistics(list_bbox, self.x_stride, self.y_stride)
        # 优先 左右 分割
        is_split, high_priority, low_priority, split_x = self._try_split_left_right(list_bbox, x_grid, x_min)
        if is_split:
            logger.debug(f'左右分割, split_x={split_x}')
            split_line = (split_x, y_min, split_x, y_max)
            line_collector.append(split_line)
            pass
        if not is_split:
            is_split, high_priority, low_priority, split_y = self._try_split_top_bottom(list_bbox, y_grid, y_min)
            if is_split:
                logger.debug(f'上下分割, split_y={split_y}')
                split_line = (x_min, split_y, x_max, split_y)
                line_collector.append(split_line)

        if is_split:
            high_bbox = self.split(high_priority, line_collector)
            low_bbox = self.split(low_priority, line_collector)
            return high_bbox + low_bbox
        else:
            # 这些 bbox 紧密连接在一起, 无法再进行切割
            logger.debug(f'无法再分割, len(list_bbox)={len(list_bbox)}')
            return self._sort_by_y0(list_bbox)

    def split_to_tree(self, list_bbox) -> SplitTree:
        if len(list_bbox) <= 2:
            return SplitTree.leaf(self._sort_by_y0(list_bbox))

        x_min, y_min, x_grid, y_grid, x_max, y_max = grid_statistics(list_bbox, self.x_stride, self.y_stride)
        # 优先 左右 分割
        is_split_left_right, left_list, right_list, split_x = self._try_split_left_right(list_bbox, x_grid, x_min)
        if is_split_left_right:
            left_tree = self.split_to_tree(left_list)
            right_tree = self.split_to_tree(right_list)
            return SplitTree.left_to_right(left=left_tree, right=right_tree, split_value=split_x)

        else:
            is_split_top_bottom, top_part, bottom_part, split_y = self._try_split_top_bottom(list_bbox, y_grid, y_min)
            if is_split_top_bottom:
                top_tree = self.split_to_tree(top_part)
                bottom_tree = self.split_to_tree(bottom_part)
                return SplitTree.top_to_bottom(top=top_tree, bottom=bottom_tree, split_value=split_y)

        # 无法进行 split
        return SplitTree.leaf(self._sort_by_y0(list_bbox))


class SpatialLayoutTreeGenerator(BaseProcessor):

    def process(self, pe: PageElement) -> None:
        list_bbox = [pe.raw_input[idx].bbox for idx in pe.layout_ele]
        spliter = BboxSpatialReorder()
        ordered_list_bbox = spliter.split(list_bbox, pe.layout_grid_line)
        # layout_statistics 仅做记录 & 展示
        x_min, y_min, x_grid, y_grid, x_max, y_max = grid_statistics(list_bbox, spliter.x_stride, spliter.y_stride)
        pe.layout_statistics = (x_min, y_min, x_grid, y_grid, x_max, y_max, spliter.x_stride, spliter.y_stride)

        for bbox in ordered_list_bbox:
            target_ele = find_index_of_bbox(bbox, pe.raw_input)
            tree_node_type = doclaynet_labels_to_tree_node_type[target_ele.label]
            tree_node = TreeNode(tree_node_type, target_ele)
            pe.layout_tree.content.append(tree_node)


def bbox_distance(base_bbox, bbox):
    """ 计算 bbox 到 base_bbox 的距离分. 这里是一个简单的计算规则. 分数越高, 越接近 """
    _, _, ds = intersection_area(bbox, base_bbox)

    # dy 考虑 bbox 在 base_bbox 上/下
    dy = min(
        math.fabs(bbox[3] - base_bbox[1]),  # bbox 在 base_bbox 上
        math.fabs(bbox[1] - base_bbox[3]),  # bbox 在 base_bbox 下
    )

    # dx 考虑: 左对齐 | 右对齐 | 中心对齐
    dx = min(
        math.fabs(bbox[0] - base_bbox[0]),  # 左对齐
        math.fabs(bbox[2] - base_bbox[2]),  # 右对齐
        math.fabs((bbox[0] + bbox[2]) / 2 - (base_bbox[0] + base_bbox[2]) / 2),  # 中心对齐
    )
    return ds, dx, dy


class MergeCaption(BaseProcessor):
    """ 调整 caption, 让 caption 与其 master在一起 """
    labels_enabled_caption = [
        TreeNodeType.image,
        TreeNodeType.table,
        TreeNodeType.figure,
        TreeNodeType.formula
    ]
    weight_overlap = 1e6
    weight_dy = -1
    weight_dx = -10

    def _bbox_distance_score(self, base_bbox, bbox):
        ds, dx, dy = bbox_distance(base_bbox, bbox)
        return ds * self.weight_overlap + dx * self.weight_dx + dy * self.weight_dy

    def match_caption_to_master(self, pe: PageElement):
        """
        对每个 caption, 将其匹配到对应的 master
        :return result_master : []
        :return result_caption : [ [], [], .. ]
        """
        content = pe.layout_tree.content
        master_nodes = [x for x in content if x.node_type in self.labels_enabled_caption]
        caption_nodes = [x for x in content if x.node_type == TreeNodeType.caption]

        result_master = []
        result_caption = []
        for caption_node in caption_nodes:
            caption_bbox = caption_node.element.bbox
            max_score, target_master = -1e9, None
            for master_node in master_nodes:
                master_bbox = master_node.element.bbox
                score = self._bbox_distance_score(caption_bbox, master_bbox)
                if score > max_score:
                    max_score, target_master = score, master_node

            if target_master is not None:
                if target_master not in result_master:
                    result_master.append(target_master)
                    result_caption.append([caption_node])
                else:
                    idx = result_master.index(target_master)
                    result_caption[idx].append(caption_node)
        return result_master, result_caption

    @staticmethod
    def build_tree_by_bbox_top(nodes: List[TreeNode]):
        """多个 node, 按照 top进行排序, 并进行简单组装
        node1.top < node2.top < node3.top, 则
        node1.right = node2
        node2.right = node3
        """
        if nodes is None or len(nodes) == 0:
            return None
        preorder = sorted(nodes, key=lambda x: x.element.bbox[1])
        root_node = nodes[0]
        next_node = nodes[0]
        for i in range(1, len(nodes)):
            node = preorder[i]
            next_node.right = node
            next_node = node
        return root_node

    def process(self, pe: PageElement) -> None:
        content = pe.layout_tree.content
        if (content is None) or len(content) == 0:
            return

        master_nodes, caption_nodes = self.match_caption_to_master(pe)
        for master, caption_list in zip(master_nodes, caption_nodes):
            # 需要把 [ master, cap1, cap2 ... ] 进行排序, 然后进行组装, root为 master
            for caption_node in caption_list:
                caption_node.parent_id = master.id

            left_tree = []  # 这些应该在 master之前
            right_tree = []  # 这些应该在 master之后
            for e in caption_list:
                e_bbox = e.element.bbox
                if (e_bbox[3] <= master.element.bbox[1]) or (e_bbox[2] <= master.element.bbox[0]):
                    left_tree.append(e)
                else:
                    right_tree.append(e)
                master.left = self.build_tree_by_bbox_top(left_tree)
                master.right = self.build_tree_by_bbox_top(right_tree)

            # 把 slave(caption) 节点, 放到 master node的 left/right上
            for caption_node in caption_list:
                pe.layout_tree.content.remove(caption_node)


class AssignBboxSeq(BaseProcessor):
    """根据生成好的 LayoutTree, 生成每个 TreeNode的 seq
    这个processor之后, 不允许再调整 layout
    """

    def __init__(self):
        super().__init__()
        self.seq = 1

    def process(self, pe: PageElement):
        layout_tree = pe.layout_tree
        self._preorder_process(layout_tree.header, pe)
        for node in layout_tree.content:
            self._preorder_process(node, pe)
        self._preorder_process(layout_tree.footer, pe)

    def _preorder_process(self, node: TreeNode, pe: PageElement) -> None:
        """先序遍历处理 TreeNode"""
        if node is None:
            return None

        self._preorder_process(node.left, pe)

        # 对当前node的处理
        node.seq = self.seq
        self.seq += 1

        # 对当前node的处理: 结束
        self._preorder_process(node.right, pe)
