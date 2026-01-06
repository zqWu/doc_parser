from typing import List

import cv2

from data_model import ObjectInstance
from wireless_table.tatr_reference import parse_table_structure
from data_model import TableCell
from table.wireless_table.wireless_table_rec import to_table_cell, to_table_cell_with_text
from utils.table_cell_utils import table_cell_to_html


def test_to_table_cell():
    cv2_img = cv2.imread('image_src/img_10.png')
    objects: List[ObjectInstance] = parse_table_structure(cv2_img)
    table_cells: List[TableCell] = to_table_cell(objects)


def test_to_table_cell_with_text():
    cv2_img = cv2.imread('image_src/img_10.png')
    objects: List[ObjectInstance] = parse_table_structure(cv2_img)
    table_cells: List[TableCell] = to_table_cell_with_text(cv2_img, objects)
    for tc in table_cells:
        print(tc)


def test_to_html():
    cv2_img = cv2.imread('image_src/img_10.png')
    objects: List[ObjectInstance] = parse_table_structure(cv2_img)
    table_cells: List[TableCell] = to_table_cell_with_text(cv2_img, objects)

    html = table_cell_to_html(table_cells)
    with open('output/table.html', 'wt') as f:
        f.write(html)


if __name__ == '__main__':
    # test_to_table_cell()
    # test_to_table_cell_with_text()
    test_to_html()
