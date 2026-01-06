import math
from collections import namedtuple
from typing import List

import shapely

from data_model import Bbox

Rectangle = namedtuple('Rectangle', 'xmin ymin xmax ymax')


def is_dot_near(p1, p2, tolerance):
    """判断2个值是否 接近"""
    return abs(p1 - p2) <= tolerance


def is_dot_near_vertex(x, y, bbox: Bbox, tolerance):
    """
    判断(x,y)是否靠近 bbox的某个顶点
    :param x:
    :param y:
    :param bbox:
    :param tolerance:
    :return: (bool, p1, p2) 靠近的顶点, 如果没有则为 (False, None,None)
    """

    if is_dot_near(x, bbox.left, tolerance):
        if is_dot_near(y, bbox.top, tolerance):
            # left,top
            return True, bbox.left, bbox.top
        elif is_dot_near(y, bbox.bottom, tolerance):
            # left btm
            return True, bbox.left, bbox.bottom

    elif is_dot_near(x, bbox.right, tolerance):
        if is_dot_near(y, bbox.top, tolerance):
            # right top
            return True, bbox.right, bbox.top
        elif is_dot_near(y, bbox.bottom, tolerance):
            # right btm
            return True, bbox.right, bbox.bottom

    return False, None, None


def any_overlap(result: List[Bbox]):
    """在一组 bbox中, 查找任意 1对 重叠的 bbox"""
    for i in range(len(result)):
        bbox0 = result[i]
        for j in range(i + 1, len(result)):
            bbox1 = result[j]
            dx, dy, ds = intersection_area(bbox0, bbox1)
            if ds > 0:
                return True, bbox0, bbox1
    return False, None, None


def polygons_area(polygons) -> float:
    """计算多个 polygon的 面积和, 不考虑交叉"""
    sum_area = 0
    for polygon in polygons:
        coords = []
        for j in range(0, len(polygon), 2):
            coords.append((polygon[j], polygon[j + 1]))
        pg = shapely.Polygon(coords)
        sum_area += pg.area
    return sum_area


def is_bbox1_contain_bbox2(bbox1: Bbox, bbox2: Bbox, tolerance=0):
    """
    判断 bbox1 是否包含 bbox2
    :param bbox1:
    :param bbox2:
    :param tolerance: 允许的误差
    :return:
    """
    return ((bbox1.left - tolerance <= bbox2.left)
            and (bbox1.top - tolerance <= bbox2.top)
            and (bbox1.right + tolerance >= bbox2.right)
            and (bbox1.bottom + tolerance >= bbox2.bottom))


def is_big_contain_small_on_same_edge(big: Bbox, small: Bbox, tolerance=0):
    """
    判断 small 在 big 内部, 且至少共享一条边
    并对这种情况进行处理, 把 区域进行 分割或合并
    :param big: 较大的 bbox
    :param small: 较小的 bbox
    :param tolerance: 允许的误差范围
    :return: (bool, [bbox_list])  bool: 是否包含且共享一条边. bbox_list=切分后的bbox
    """

    def _close_enough(list_distance: List, _tolerance):
        x = [e for e in list_distance if abs(e) > _tolerance]
        return len(x) == 0

    if not is_bbox1_contain_bbox2(big, small, tolerance):
        return False, None

    action = 'split_big'  # merge_small
    # 如果 bbox1分数低, 则进行裁切, 如果 bbox2分数低, 则进行合并
    if big.score < 0.8 or small.score < 0.8:
        # print(f'overlap low score {bbox1}, {bbox2}')
        if big.score <= small.score:
            action = 'split_big'  # 把大的bbox 切分
        else:
            action = 'merge_small'  # 把小的进行merge
    print(f'处理 overlap: {action}, big={big}, small={small}')
    if action == 'merge_small':
        return True, [big]

    # 以下 split_big
    d_left, d_right = big.left - small.left, big.right - small.right
    d_top, d_btm = big.top - small.top, big.bottom - small.bottom

    # 上边共享 top相等, left,  right相等. bbox1.top=bbox2.btm
    if _close_enough([d_top, d_left, d_right], tolerance):
        return True, [small, Bbox(big.left, small.bottom, big.right, big.bottom)]

    # 下边共享 top相等, left,  right相等. bbox1.btm = bbox2.top
    if _close_enough([d_btm, d_left, d_right], tolerance):
        return True, [small, Bbox(big.left, big.top, big.right, small.top)]

    # 左边共享 left相等, top,btm相等. bbox1.left=bbox2.right
    if _close_enough([d_left, d_top, d_btm], tolerance):
        return True, [small, Bbox(small.right, big.top, big.right, small.top)]

    # 右边边共享 right相等, top,btm相等. bbox1.right=bbox2.left
    if _close_enough([d_right, d_top, d_btm], tolerance):
        return True, [small, Bbox(big.left, big.top, small.left, small.top)]

    return False, None


def intersection_area(a: Bbox, b: Bbox):
    """计算2个 Bbox 的交集
    (dx, dy, ds)
    dx < 0 表示x方向的举例是 -dx. dx>0表示 x方向有重叠
    ds =0: 无重叠
    """
    dx = min(a.right, b.right) - max(a.left, b.left)
    dy = min(a.bottom, b.bottom) - max(a.top, b.top)
    ds = 0
    if (dx >= 0) and (dy >= 0):
        ds = dx * dy
    return dx, dy, ds


def crop_cv2_image(cv2_image, bbox, padding=0):
    """
    在 cv2_image上截图, 截图大小为 bbox, 并使用padding
    :param cv2_image:
    :param bbox:
    :param padding:
    :return:
    """
    left, top = math.floor(bbox.left - padding), math.floor(bbox.top - padding)
    left, top = max(left, 0), max(top, 0)

    h, w, _ = cv2_image.shape
    right, btm = math.ceil(bbox.right + padding), math.ceil(bbox.bottom + padding)
    right, btm = min(right, w - 1), min(btm, h - 1)
    return cv2_image[top:btm, left:right]


def encompass_bbox_list(bbox_list: List[Bbox]) -> (Bbox, float, float):
    """得到 bbox_list的一个包络"""
    x_min, x_max, y_min, y_max = 1e6, 0, 1e6, 0  # 整个 bbox_list构成的大矩形
    for bbox in bbox_list:
        x_min = min(x_min, bbox.left)
        x_max = max(x_max, bbox.right)
        y_min = min(y_min, bbox.top)
        y_max = max(y_max, bbox.bottom)
    x_min = max(0, x_min)
    y_min = max(0, y_min)
    return Bbox(x_min, y_min, x_max, y_max)


def _all_overlap(border_bbox, other_bbox_list: List[Bbox]):
    adj_list = []
    for bbox in other_bbox_list:
        dx, dy, ds = intersection_area(bbox, border_bbox)
        if dx > 1 and dy > 1:
            adj_list.append(bbox)
    return adj_list


def expand_bbox_to_adjacent(border_bbox, adjacent_list, encompass, step=5):
    """将 border_bbox进行扩张, 四面(通常是三面, 有1面/2面是边缘) 碰到其他的 bbox或边界
    !!注意: 这种扩张方式带来的结果 不是明确的, 与扩张顺序有关
    目前算法:  left, right, top, bottom 扩张, 直到遇到 边界

    :param border_bbox: 进行扩张的 bbox. 见下图
    :param adjacent_list: 不动, 作为 adjacent bbox. 下图中多 adj_bbox_i
    :param encompass: 包含所有的bbox, 扩张必须在这里面进行, 下图中的最大矩形
    :param step: 扩张时的步长
    +----------------------------------------+
    |                                        |
    |  +------------+                        |
    |  | adj_bbox_1 |                        |
    |  +------------+                        |
    |                                        |
    |  +-------------+                       |
    |  |             |    +------------+     |
    |  | border_bbox |    | adj_bbox_2 |     |
    |  |             |    +------------+     |
    |  +-------------+                       |
    |                                        |
    +----------------------------------------+
    """

    # expand_left
    if border_bbox.left > encompass.left:  # 左边可以扩张
        done = False
        while not done:
            border_bbox.left = max(border_bbox.left - step, encompass.left)
            overlap_list = _all_overlap(border_bbox, adjacent_list)
            if len(overlap_list) > 0:
                all_rights = [e.right for e in overlap_list]
                border_bbox.left = max(all_rights)
                done = True
            elif abs(border_bbox.left - encompass.left) < 1e-6:
                done = True

    # expand_right
    if border_bbox.right < encompass.right:
        done = False
        while not done:
            border_bbox.right = min(border_bbox.right + step, encompass.right)
            overlap_list = _all_overlap(border_bbox, adjacent_list)
            if len(overlap_list) > 0:
                all_left = [e.left for e in overlap_list]
                border_bbox.right = min(all_left)
                done = True
            elif abs(border_bbox.right - encompass.right) < 1e-6:
                done = True

    # expand_top
    if border_bbox.top > encompass.top:
        done = False
        while not done:
            border_bbox.top = max(border_bbox.top - step, encompass.top)
            overlap_list = _all_overlap(border_bbox, adjacent_list)
            if len(overlap_list) > 0:
                all_bottom = [e.bottom for e in overlap_list]
                border_bbox.top = max(all_bottom)
                done = True
            elif abs(border_bbox.top - encompass.top) < 1e-6:
                done = True

    # expand_btm
    if border_bbox.bottom < encompass.bottom:
        done = False
        while not done:
            border_bbox.bottom = min(border_bbox.bottom + step, encompass.bottom)
            overlap_list = _all_overlap(border_bbox, adjacent_list)
            if len(overlap_list) > 0:
                all_top = [e.top for e in overlap_list]
                border_bbox.bottom = min(all_top)
                done = True
            elif abs(border_bbox.bottom - encompass.bottom) < 1e-6:
                done = True
    # print(f'{origin_border_bbox} -> {border_bbox}')
    return border_bbox
