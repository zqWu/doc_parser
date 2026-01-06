from typing import Optional, List

from data_model import TableCell
from utils.table_cell_utils import table_cell_to_html, table_cell_to_md
from table.wired_table.wired_table_rec import wired_img_to_table_cell
from table.wireless_table.wireless_table_rec import wireless_img_to_table_cell


def image_to_table_cell(cv2_img, wire_type='auto') -> (str, Optional[List[TableCell]]):
    """从 cv2_img中 获取 List[TableCell]"""
    if wire_type == 'wireless':
        return wire_type, wireless_img_to_table_cell(cv2_img)

    if wire_type == 'wired':
        return wire_type, wired_img_to_table_cell(cv2_img)

    if wire_type == 'auto':
        cells: List[TableCell] = wired_img_to_table_cell(cv2_img)

        if cells is not None:
            return 'wired', cells
        else:
            cells = wireless_img_to_table_cell(cv2_img)
            return 'wireless', cells

    raise f'has_line 传递了一个不识别的值 {wire_type}'


def table_to_html(cv2_img, wire_type='auto') -> (str, str):
    """
    :param cv2_img: 表格图像
    :param wire_type: 按照哪种方式处理, auto | wired | wireless
    :return: (wire_type:str, html:str)
    """
    result_wire_type, table_cells = image_to_table_cell(cv2_img, wire_type)
    if table_cells is None:
        raise f'has_line 传递了一个不识别的值 {wire_type}'

    return result_wire_type, table_cell_to_html(table_cells)


def table_to_md(cv2_img, wire_type='auto') -> (str, str):
    """
    :param cv2_img:
    :param wire_type:
    :return:
    """
    result_wire_type, table_cells = image_to_table_cell(cv2_img, wire_type)
    if table_cells is None:
        raise f'has_line 传递了一个不识别的值 {wire_type}'

    return result_wire_type, table_cell_to_md(table_cells)
