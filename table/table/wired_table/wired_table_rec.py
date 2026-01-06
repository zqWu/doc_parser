from typing import List, Optional

from data_model import Cell
from data_model import RowColumn, TableCell
from utils.geo_utils import crop_cv2_image, polygons_area, is_dot_near
from wired_table import (
    parse_table_structure,
    polygons_to_non_overlap_bbox
)
from wired_table.process_config import (
    bbox_area_over_table_area_threshold,
    boarder_align_tolerance,
    vertex_adj_row_column_tolerance
)

from ext_api.ocr.api_ocr import OcrAPI

ocr_api = OcrAPI()


def parse_cell(cv2_img, text_ocr=True) -> List[Cell]:
    """
    :param cv2_img: 有线表格图片
    :param text_ocr: 是否进行文字识别
    :return: List[Cell]
    """
    parse_result = parse_table_structure(cv2_img)
    polygons = parse_result['polygons']
    cv2_img_area = cv2_img.shape[0] * cv2_img.shape[1]
    pg_area = polygons_area(polygons)
    # 如果图表面积占比太小, 则认为不是有线表格
    if pg_area / cv2_img_area < bbox_area_over_table_area_threshold:
        return []

    bbox_list = polygons_to_non_overlap_bbox(cv2_img, polygons)
    result = []
    for i, bbox in enumerate(bbox_list):
        text = None
        if text_ocr:
            crop_img = crop_cv2_image(cv2_img, bbox)
            text, _ = ocr_api.to_text_may_throw(crop_img)
        result.append(Cell(bbox, text))
    return result


def is_leak(table_cells: List[TableCell]):
    """判断是否存在 泄露的面积
    该面积存在与整个 table中, 但是却不属于任何一个 cell
    """
    threshold = 15 * 15 * 4  # 4个 15x15 大小的bbox
    s_table, s_bbox = _leak_area_of_table_with_compensate_edge(table_cells)
    s_leak = s_table - s_bbox
    leak_p = (s_table - s_bbox) * 100 / s_table

    if (s_leak > threshold) and (leak_p > 1):  # 1% percent
        leaky = True
    else:
        leaky = False
    return leaky


def _insert_if_not_near(dot_list: List, to_insert_value, tolerance) -> None:
    """ 依序插入一个坐标 value, 如果 value很接近已经存在的坐标, 则忽略
    :param dot_list: 排序好的点坐标, 从小达到
    :param to_insert_value: 需要插入的坐标
    :return:
    """
    if len(dot_list) == 0:
        dot_list.append(to_insert_value)
        return

    for i in range(len(dot_list)):
        p0 = dot_list[i]
        if is_dot_near(to_insert_value, p0, tolerance):
            return
        if p0 > to_insert_value:
            dot_list.insert(i, to_insert_value)
            return
    dot_list.append(to_insert_value)


def parse_rows_and_columns(cell_list: List[Cell]):
    """从 离散的 bbox中, 得到 columns
    要求 bbox 之间相互接近
    :param cell_list: bbox list
    :return columns
    """
    # 首先收集所有的 坐标点
    cols_dot = []
    rows_dot = []
    for cell in cell_list:
        bbox = cell.bbox
        _insert_if_not_near(cols_dot, bbox.left, tolerance=vertex_adj_row_column_tolerance)
        _insert_if_not_near(cols_dot, bbox.right, tolerance=vertex_adj_row_column_tolerance)
        _insert_if_not_near(rows_dot, bbox.top, tolerance=vertex_adj_row_column_tolerance)
        _insert_if_not_near(rows_dot, bbox.bottom, tolerance=vertex_adj_row_column_tolerance)

    # 根据坐标点 划分 cols rows
    cols = [RowColumn(cols_dot[i], cols_dot[i + 1]) for i in range(len(cols_dot) - 1)]
    rows = [RowColumn(rows_dot[i], rows_dot[i + 1]) for i in range(len(rows_dot) - 1)]
    return rows, cols


def to_table_cell(rows: List[RowColumn], cols: List[RowColumn], cells: List[Cell]) -> List[TableCell]:
    """把cell 填充一些 表格信息
    该 cell 的起始行/列, colspan rowspan
    """

    def is_vertex_adj(p1, p2):
        return is_dot_near(p1, p2, vertex_adj_row_column_tolerance)

    table_cells: List[TableCell] = []
    for cell in cells:
        bbox = cell.bbox

        left, top, right, btm = bbox.left, bbox.top, bbox.right, bbox.bottom
        if is_vertex_adj(left, right) or is_vertex_adj(top, btm):
            # 很小的cell, 由于近似值导致的, 不是有效的cell
            continue

        # 找到 cell 所属的 row
        row_start, row_end = -1, -1
        for idx, row in enumerate(rows):
            if row_start == -1:
                if (top < row.start) or (is_vertex_adj(top, row.start)):
                    # (left 接近 row.start) 或 (left < row.start)
                    row_start = idx
            if row_end == -1:
                if (btm < row.end) or (is_vertex_adj(btm, row.end)):
                    row_end = idx
        rowspan = row_end - row_start + 1

        # 找到 cell 所属的 column
        col_start, col_end = -1, -1
        for idx, col in enumerate(cols):
            if col_start == -1:
                if (left < col.start) or (is_vertex_adj(left, col.start)):
                    # (left 接近 row.start) 或 (left < row.start)
                    col_start = idx
            if col_end == -1:
                if (right < col.end) or (is_vertex_adj(right, col.end)):
                    col_end = idx
        colspan = col_end - col_start + 1
        #
        table_cell = TableCell.from_bbox(cell, row_start, col_start, rowspan, colspan)
        table_cells.append(table_cell)
    return table_cells


def wired_img_to_table_cell(cv2_img) -> Optional[List[TableCell]]:
    try:
        cells: List[Cell] = parse_cell(cv2_img, text_ocr=True)
        if len(cells) <= 0:
            return None

        rows, cols = parse_rows_and_columns(cells)
        table_cells = to_table_cell(rows, cols, cells)

        if len(table_cells) <= 0:
            return None

        if is_leak(table_cells):
            return None

        return table_cells

    except Exception as ex:
        return None


def _leak_area_of_table_with_compensate_edge(table_cells: List[TableCell]) -> (float, float):
    """计算 table_area - sum(all bbox area), 带边缘补偿"""
    x_min, y_min = 1e6, 1e6
    x_max, y_max = 0, 0
    sum_bbox_area = 0

    for table_cell in table_cells:
        bbox = table_cell.bbox
        x_min = min(x_min, bbox.left)
        y_min = min(y_min, bbox.top)
        x_max = max(x_max, bbox.right)
        y_max = max(y_max, bbox.bottom)

    for table_cell in table_cells:
        bbox = table_cell.bbox
        # sum_bbox_area += bbox.area() # 如果没有边缘补偿 = 直接计算bbox面积

        # 图像边缘对齐处理, 这样边缘误差得到补偿
        left, top, right, btm = bbox.left, bbox.top, bbox.right, bbox.bottom
        if bbox.left - x_min < boarder_align_tolerance:
            left = x_min
        if bbox.top - y_min < boarder_align_tolerance:
            top = y_min
        if x_max - bbox.right < boarder_align_tolerance:
            right = x_max
        if y_max - bbox.bottom < boarder_align_tolerance:
            btm = y_max

        sum_bbox_area += (right - left) * (btm - top)

    table_area = (x_max - x_min) * (y_max - y_min)
    return table_area, sum_bbox_area
