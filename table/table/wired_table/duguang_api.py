"""
读光 模型
https://www.modelscope.cn/models/damo/cv_dla34_table-structure-recognition_cycle-centernet/summary
问题:
    边界上的 bbox 不能被正确识别  patch_border.py
    遗漏bbox patch_border2.py
    读光会把 长横线 认为是 一
"""
import os
from typing import List

from modelscope.hub.snapshot_download import snapshot_download
from modelscope.pipelines import pipeline
from modelscope.utils.constant import Tasks

from data_model import Bbox
from models import local_model_path
from patch_border import patch_boundary_bbox
from utils.geo_utils import (
    intersection_area,
    any_overlap,
    is_big_contain_small_on_same_edge,
    is_dot_near_vertex)
from table.wired_table.patch_omit_text import patch_omit_text_bbox
from table.wired_table.process_config import (
    bbox_min_h,
    bbox_min_w,
    slight_overlap_threshold,
    bbox_init_score,
    factor_not_4_point,
    factor_not_rect,
    vertex_align_tolerance,
    bbox_inside_adj_tolerance,
    border_scan_step
)

model_name = 'damo/cv_dla34_table-structure-recognition_cycle-centernet'
model_local_path = local_model_path(model_name)  # <project_root>/models/hf_tatr
# model_local_path = '/home/test/.cache/modelscope/hub/damo/cv_dla34_table-structure-recognition_cycle-centernet'

if not os.path.exists(model_local_path):
    print(f'下载: 读光模型 {model_name}')
    model_local_path = snapshot_download(model_name)
    print(model_local_path)
table_recognition = pipeline(Tasks.table_recognition, model=model_local_path)


def parse_table_structure(cv2_img) -> dict:
    """
    :param cv2_img: 有限表格图片
    :return: {polygons: [ [多边形点], [多边形点], ... ] }, [多边形点]=[x1,y1,x2,y2, ...]
    问题: polygon之间有重叠
    """
    result = table_recognition(cv2_img)
    return result


def _polygon_to_bbox(polygon) -> Bbox:
    """    构造一个矩形, 能够把 多边形 包络 """
    left, top, right, btm = 1e6, 1e6, 0, 0

    # 得到一个矩形, 能够包络这个 polygon
    for j in range(0, len(polygon), 2):
        x, y = polygon[j], polygon[j + 1]
        left, right = min(left, x), max(right, x)
        top, btm = min(top, y), max(btm, y)

    bbox = Bbox(left, top, right, btm, bbox_init_score)

    # 判断该多边形是矩形, 矩形4个点(x,y)
    if len(polygon) != 8:
        print(f'duguang_api 非4点组成的bbox')
        bbox.score *= factor_not_4_point

    for j in range(0, len(polygon), 2):
        x, y = polygon[j], polygon[j + 1]
        # x,y 必须足够靠近包络矩形的某个顶点，否则是个不规则4边形
        is_near_vertex, _, _ = is_dot_near_vertex(x, y, bbox, vertex_align_tolerance)
        if not is_near_vertex:
            print(f'duguang_api 多边形顶点非bbox顶点 x,y={x, y}, bbox={bbox}')
            bbox.score *= factor_not_rect

    return bbox


def _split_bbox_if_overlap(bbox0: Bbox, bbox1: Bbox) -> List[Bbox]:
    """对于有重叠的bbox, 需要处理, 得到不重叠的 bbox_list"""
    dx, dy, ds = intersection_area(bbox0, bbox1)

    if ds <= 0:
        # case1: not overlap
        return [bbox0, bbox1]

    # 忽略掉 trivial bbox
    non_trivial = [bbox0, bbox1]
    _remove_trivial_bbox_in_place(non_trivial)
    if len(non_trivial) < 2:
        return non_trivial

    # case2-1: slight overlap
    if 0 < dx <= slight_overlap_threshold:
        # print('slight overlap on x')
        # 在x方向上少量重叠
        if bbox0.right - bbox1.left == dx:
            bbox0.right -= dx / 2
            bbox1.left = bbox0.right
        else:
            bbox1.right -= dx / 2
            bbox0.left = bbox1.right
        return [bbox0, bbox1]

    if 0 < dy <= slight_overlap_threshold:
        # print('slight overlap on y')
        # 在y方向上少量重叠
        if bbox0.bottom - bbox1.top == dy:
            bbox0.bottom -= dy / 2
            bbox1.top = bbox0.bottom
        else:
            bbox1.bottom -= dy / 2
            bbox0.top = bbox1.bottom
        return [bbox0, bbox1]

    if bbox0.area() < bbox1.area():
        small, big = bbox0, bbox1
    else:
        small, big = bbox1, bbox0

    # case2-2: largely overlap
    # 分为几种 case - 包含关系 | 非包含关系
    # 包含关系中, 拆成大小2个 cell 并不一定合理!!
    # print('大面积 overlap')
    inside_same_edge, split_bbox = is_big_contain_small_on_same_edge(big, small, bbox_inside_adj_tolerance)
    if inside_same_edge:
        return split_bbox
    else:
        # 比较 score, 忽略掉不正常的 bbox,
        score_low = bbox0 if bbox0.score < bbox1.score else bbox1
        score_high = bbox0 if bbox0.score > bbox1.score else bbox1
        if score_low.score < 0.8:
            print(f'duguang_api 不正常大面积重叠, 丢弃 {score_low}')
            return [score_high]

        print(f'duguang_api error: 大范围 overlap 但是不重合 {bbox0}, {bbox1}')
        raise 'TODO 大范围重合但不包含的case'


def _remove_trivial_bbox_in_place(bbox_list: List[Bbox]):
    """对于一些 无内容的bbox, 进行移除
    trivial bbox指 w/h 特别小
    """

    def _is_bbox_trivial(e: Bbox):
        """bbox是否trivial"""
        return e.height() < bbox_min_h or e.width() < bbox_min_w

    to_remove = [e for e in bbox_list if _is_bbox_trivial(e)]
    for e in to_remove:
        bbox_list.remove(e)


def polygons_to_non_overlap_bbox(cv2_img, polygons) -> List[Bbox]:
    """ polygons => 不重叠的 矩形"""
    # polygon => bbox
    result: List[Bbox] = []
    for i in range(len(polygons)):
        polygon = polygons[i]
        bbox = _polygon_to_bbox(polygon)
        result.append(bbox)

    while True:
        # _remove_trivial_bbox_in_place(result)
        overlap, bbox0, bbox1 = any_overlap(result)
        if not overlap:
            break

        split_bbox: List[Bbox] = _split_bbox_if_overlap(bbox0, bbox1)

        # 移除 [bbox0,bbox1], 加入 split_bbox
        for bbox in result:
            if bbox != bbox0 and bbox != bbox1:
                split_bbox.append(bbox)
        result = split_bbox

    # bbox 补丁
    # border_scan_step = 7
    patch_boundary_bbox(result, border_scan_step)

    patch_omit_text_bbox(cv2_img, result)
    _remove_trivial_bbox_in_place(result)
    return result
