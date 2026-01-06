"""无线表格处理"""
from dataclasses import dataclass
from typing import List

from data_model import ObjectInstance, Bbox, Cell
from data_model import TableCell
from utils.geo_utils import intersection_area, crop_cv2_image
from wireless_table.tatr_reference import parse_table_structure

from ext_api.ocr.api_ocr import OcrAPI

ocr_api = OcrAPI()

cell_overlap_area_threshold = 0.1


@dataclass
class BasicCell:
    bbox: Bbox
    idx_row: int
    idx_col: int

    def to_table_cell(self):
        cell = Cell(self.bbox, None)
        return TableCell.from_bbox(cell, self.idx_row, self.idx_col, 1, 1)


def _merge_basic_cells(related_bbox: List[BasicCell]) -> TableCell:
    # (先按行, 行内按列) 进行排序
    related_bbox.sort(key=lambda k: 10000 * k.idx_row + k.idx_col)
    left_top_cell = related_bbox[0]
    right_btm_cell = related_bbox[-1]
    #
    span_bbox = Bbox(left_top_cell.bbox.left,
                     left_top_cell.bbox.top,
                     right_btm_cell.bbox.right,
                     right_btm_cell.bbox.bottom)
    basic_cell = Cell(span_bbox, None)
    row_start = left_top_cell.idx_row
    col_start = left_top_cell.idx_col
    rowspan = right_btm_cell.idx_row - row_start + 1
    colspan = right_btm_cell.idx_col - col_start + 1
    return TableCell.from_bbox(basic_cell, row_start, col_start, rowspan, colspan)


def _combine_row_col(objects: List[ObjectInstance]) -> List[BasicCell]:
    # table column
    # table row
    # table spanning cell
    rows = [e for e in objects if e.label == 'table row']
    rows.sort(key=lambda k: k.bbox.top)

    cols = [e for e in objects if e.label == 'table column']
    cols.sort(key=lambda k: k.bbox.left)

    basic_cells: List[BasicCell] = []  # 存放 row x col 个 cell
    for idx_row, row in enumerate(rows):
        for idx_col, col in enumerate(cols):
            bbox = Bbox(
                left=col.bbox.left,
                top=row.bbox.top,
                right=col.bbox.right,
                bottom=row.bbox.bottom
            )
            basic_cells.append(BasicCell(bbox, idx_row, idx_col))
    return basic_cells


def to_table_cell(objects: List[ObjectInstance]) -> List[TableCell]:
    basic_cells = _combine_row_col(objects)
    # 对每个 span, 把关联的 basic cell 全部找到
    table_cells: List[TableCell] = []
    spans = [e for e in objects if e.label == 'table spanning cell']
    for span_object in spans:
        related_bbox = []
        for basic_cell in basic_cells:
            dx, dy, ds = intersection_area(basic_cell.bbox, span_object.bbox)
            if ds / basic_cell.bbox.area() > cell_overlap_area_threshold:
                related_bbox.append(basic_cell)
        if len(related_bbox) > 0:
            table_cells.append(_merge_basic_cells(related_bbox))
        for basic_cell in related_bbox:
            basic_cells.remove(basic_cell)

    for basic_cell in basic_cells:
        table_cells.append(basic_cell.to_table_cell())

    return table_cells


def to_table_cell_with_text(cv2_img, objects: List[ObjectInstance]) -> List[TableCell]:
    table_cells = to_table_cell(objects)

    for tc in table_cells:
        crop_img = crop_cv2_image(cv2_img, tc.bbox, padding=1)
        text, _ = ocr_api.to_text_may_throw(crop_img)
        tc.text = text

    return table_cells


def wireless_img_to_table_cell(cv2_img):
    objects: List[ObjectInstance] = parse_table_structure(cv2_img)
    return to_table_cell_with_text(cv2_img, objects)
