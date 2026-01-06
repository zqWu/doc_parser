import os
import traceback
from typing import List

import cv2

from data_model import Cell
from utils.cv2_utils import draw_bbox
from utils.table_cell_utils import table_cell_to_html
from table.wired_table.wired_table_rec import (
    parse_cell,
    parse_rows_and_columns,
    to_table_cell,
    is_leak,
)


def test_parse_table_to_cell(image_path):
    img = cv2.imread(image_path)
    result: List[Cell] = parse_cell(img)
    for i, ele in enumerate(result):
        print(f'idx={i}, {ele}')
        bbox, text = ele.bbox, ele.text
        draw_bbox(img, bbox)
    cv2.imwrite('output/cells.png', img)


def test_parse_rows_and_columns(image_path):
    img = cv2.imread(image_path)
    cells = parse_cell(img, text_ocr=False)
    rows, cols = parse_rows_and_columns(cells)
    print('======== rows ========')
    for row in rows:
        print(row)
    print('======== cols ========')
    for col in cols:
        print(col)


def test_to_html(image_path):
    img = cv2.imread(image_path)
    cells = parse_cell(img, text_ocr=True)
    rows, cols = parse_rows_and_columns(cells)
    table_cells = to_table_cell(rows, cols, cells)

    html = table_cell_to_html(table_cells)
    with open('output/table.html', 'wt') as f:
        f.write(html)


def test_is_table(image_path):
    img = cv2.imread(image_path)
    try:
        cells: List[Cell] = parse_cell(img, text_ocr=False)
        if len(cells) <= 0:
            print(f'{image_path} not table, len(cells)<=0')
            return

        rows, cols = parse_rows_and_columns(cells)
        table_cells = to_table_cell(rows, cols, cells)

        if is_leak(table_cells):
            print(f'{image_path} not table')
        else:
            print(f'{image_path} is  table')
    except Exception as ex:
        traceback.print_exc()
        print(f'fail process {image_path}')


def test_one(image_path):
    test_is_table(image_path)
    test_parse_table_to_cell(image_path)
    test_parse_rows_and_columns(image_path)
    test_to_html(image_path)


def test_all():
    folder = 'image_src'
    all_files = os.listdir(folder)
    for a_file in all_files:
        if a_file.endswith('.png'):
            image_path = os.path.join(folder, a_file)
            test_one(image_path)


if __name__ == '__main__':
    test_one('../../../image_src/weird_254.png')
    # test_all()
    pass
