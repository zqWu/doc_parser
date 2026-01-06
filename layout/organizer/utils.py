import math
from collections import namedtuple
from typing import Union, List

Rectangle = namedtuple('Rectangle', 'xmin ymin xmax ymax')


def intersection_area(bbox1, bbox2):
    """计算2个 rectangle 的交集
    (dx, dy, ds)
    dx < 0 表示x方向的举例是 -dx. dx>0表示 x方向有重叠
    ds =0: 无重叠
    """
    a = Rectangle(bbox1[0], bbox1[1], bbox1[2], bbox1[3])
    b = Rectangle(bbox2[0], bbox2[1], bbox2[2], bbox2[3])
    dx = min(a.xmax, b.xmax) - max(a.xmin, b.xmin)
    dy = min(a.ymax, b.ymax) - max(a.ymin, b.ymin)
    ds = 0
    if (dx >= 0) and (dy >= 0):
        ds = dx * dy
    return dx, dy, ds


def area_bbox(bbox: List[Union[int, float]]):
    left, top, right, bottom = bbox[0], bbox[1], bbox[2], bbox[3]
    return (right - left) * (bottom - top)


def iou(bbox1, bbox2):
    _, _, ds = intersection_area(bbox1, bbox2)
    s_sum = area_bbox(bbox1) + area_bbox(bbox2) - ds
    return ds / s_sum


def crop_cv2_image(cv2_image, bbox):
    return cv2_image[bbox[1]:bbox[3], bbox[0]:bbox[2]]


def crop_pil_image(pil_image, bbox):
    return pil_image.crop(bbox)


def grid_statistics(list_bbox, x_stride, y_stride):
    """
    将 bbox 投影到 x, y 方向, 并叠加权重
    比如 bboxA [ 100, 200, 120, 220]
    x网格:       x_grid  = [0,10), [10,20), ... [100,110), [110,120) ... 连续坐标分割为grid
    初始   x_grid_weight =    0  ,    0   ,         0,        0,         每个grid中的权重和, 初始都=0
    投影后 x_grid_weight =    0  ,    0   ,         1,        1,         bboxA 在 x方向, 对 100~120上分布的grid 造成了权重的增加
    :return
        x_min, y_min, x_max, y_max :
        x_grid, y_grid: 各个bbox在 grid上的投影累计
    """
    x_min, y_min, x_max, y_max = 1e6, 1e6, 0, 0
    for bbox in list_bbox:
        x_min, y_min = min(x_min, bbox[0]), min(y_min, bbox[1])
        x_max, y_max = max(x_max, bbox[2]), max(y_max, bbox[3])
    x_grid_count = math.ceil((x_max - x_min) / x_stride)
    y_grid_count = math.ceil((y_max - y_min) / y_stride)
    x_grid = [0 for _ in range(x_grid_count)]
    y_grid = [0 for _ in range(y_grid_count)]
    #
    for bbox in list_bbox:
        # x 方向的区间
        grid_idx_x_min = math.floor((bbox[0] - x_min) / x_stride)
        grid_idx_x_max = math.floor((bbox[2] - x_min) / x_stride) + 1  # exclude
        if grid_idx_x_max > len(x_grid):
            grid_idx_x_max = len(x_grid)
        for i in range(grid_idx_x_min, grid_idx_x_max):
            x_grid[i] += 1

        # y 方向区间
        grid_idx_y_min = math.floor((bbox[1] - y_min) / x_stride)
        grid_idx_y_max = math.floor((bbox[3] - y_min) / x_stride) + 1  # exclude
        if grid_idx_y_max > len(y_grid):
            grid_idx_y_max = len(y_grid)
        for i in range(grid_idx_y_min, grid_idx_y_max):
            y_grid[i] += 1

    return x_min, y_min, x_grid, y_grid, x_max, y_max


def longest_zero_sublist(one_list):
    """统计一个 [i1, i2, .... iN] 数组中, 最长 0 子序列
    return:
    g_idx_begin_include: 子序列 开始 idx(包含)
    g_idx_end_exclude: 子序列 结束 idx(不包含)
    g_max_len: 子序列长度 = g_idx_end_exclude - g_idx_begin_include
    """
    g_idx_begin_include = -1
    g_idx_end_exclude = -1
    g_max_len = -1

    len_list = len(one_list)
    for idx in range(len_list):
        ele = one_list[idx]
        if ele == 0:
            idx_begin = idx
            while idx < len_list and one_list[idx] == 0:
                idx = idx + 1
            idx_end = idx
            local_len = idx_end - idx_begin
            if local_len >= g_max_len:
                g_idx_begin_include = idx_begin
                g_idx_end_exclude = idx_end
                g_max_len = local_len
    return g_idx_begin_include, g_idx_end_exclude, g_max_len


def zero_sublist(one_list):
    """
    统计一个 [i1, i2, ... iN ] 数组中, 0子序列
    如 [ 0, 0, 3, 4, 0, 1 ] => [ (0,2), (4,5) ]
    :param one_list:
    :return:
    """
    zero_grid = []  # (idx_begin, idx_end_exclude)
    idx_begin_include = -1
    for idx, count_num in enumerate(one_list):
        if count_num == 0:
            if idx_begin_include == -1:
                idx_begin_include = idx
        else:
            if idx_begin_include == -1:
                pass
            else:
                zero_grid.append((idx_begin_include, idx))
                idx_begin_include = -1
    return zero_grid


def find_index_of_bbox(bbox, list_element):
    for ele in list_element:
        _bbox = ele.bbox
        if (bbox[0] == _bbox[0]
                and bbox[1] == _bbox[1]
                and bbox[2] == _bbox[2]
                and bbox[3] == _bbox[3]):
            return ele
    return None
