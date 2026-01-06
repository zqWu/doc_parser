from typing import List

from data_model import Bbox
from utils.geo_utils import intersection_area, encompass_bbox_list, expand_bbox_to_adjacent

"""
读光 模型
https://www.modelscope.cn/models/damo/cv_dla34_table-structure-recognition_cycle-centernet/summary
边界上的 bbox 不能被正确识别， 案例 05.png , img_13.png
"""


def _border_bbox(encompass: Bbox, step_size=5) -> List[Bbox]:
    """
    找到bbox边界上的区域, 并在这些区域上构建小的探测用的 bbox
    :param encompass: 大矩形
    :param step_size: 边界区域的 宽度/高度
    :return:
    """
    x_min, x_max, y_min, y_max = encompass.left, encompass.right, encompass.top, encompass.bottom
    # 构造探测用的 bbox, 这些 bbox在边缘
    detect_bbox_list = []
    # 上边缘, 从左到右扫描
    top, btm = y_min, y_min + step_size
    left = x_min
    while left + step_size < x_max:
        detect_bbox_list.append(Bbox(left, top, left + step_size, btm))
        left += step_size

    # 下边缘, 从左到右扫描
    top, btm = y_max - step_size, y_max
    left = x_min
    while left + step_size < x_max:
        detect_bbox_list.append(Bbox(left, top, left + step_size, btm))
        left += step_size

    # 左边缘, 从上到下扫描
    top = y_min
    left, right = x_min, x_min + step_size
    while top + step_size < y_max:
        detect_bbox_list.append(Bbox(left, top, right, top + step_size))
        top += step_size

    # 右边缘, 从上到下扫描
    top = y_min
    left, right = x_max - step_size, x_max
    while top + step_size < y_max:
        detect_bbox_list.append(Bbox(left, top, right, top + step_size))
        top += step_size

    return detect_bbox_list


def patch_boundary_bbox(bbox_list: List[Bbox], border_scan_step):
    """直接从 模型识别到的 bbox可能存在的问题: 边界上的 bbox 不能被正确识别， 案例 05.png , img_13.png
    对于有线表格, 其从整体上应该是一个 完整的矩形
    如果存在一个区域, 属于这个矩形, 但是不属于这个表格, 而且又位于边缘, 则需要把这个 bbox补充进去
    这个方法就是 找到是否存在这样的区域, 并进行补充
    :param: bbox_list 通过模型找到的 bbox
    :param: border_scan_step 扫描步长
    :return:
    """
    encompass_bbox = encompass_bbox_list(bbox_list)
    border_bbox_list = _border_bbox(encompass_bbox, border_scan_step)

    # 看是否有哪个 border_bbox 与 bbox_list 无相交, 代表 潜在的遗漏区域
    drop_border_bbox = []
    for border_bbox in border_bbox_list:
        for bbox in bbox_list:
            dx, dy, ds = intersection_area(border_bbox, bbox)
            if ds > 0:
                drop_border_bbox.append(border_bbox)
                break

    # 潜在的遗漏区域, 对小的bbox进行扩张, 直到达到边界
    keep_border_bbox = [e for e in border_bbox_list if e not in drop_border_bbox]
    while len(keep_border_bbox) > 0:
        patch_bbox = expand_bbox_to_adjacent(
            keep_border_bbox[0],
            bbox_list,
            encompass_bbox,
            step=border_scan_step)

        if patch_bbox:
            print(f'patch_bbox 添加 bbox:{patch_bbox}')
            bbox_list.append(patch_bbox)

        to_remove = []
        for ele in keep_border_bbox:
            _, _, ds = intersection_area(patch_bbox, ele)
            if ds > 0:
                to_remove.append(ele)
        for ele in to_remove:
            keep_border_bbox.remove(ele)
