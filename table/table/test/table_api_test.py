import cv2

from table.table_api import image_to_table_cell
from utils.handstotable_utils import table_cell_to_hot_data


def _to_handsontable(cv2_img, wire_type='auto') -> dict:
    result_wire_type, table_cells = image_to_table_cell(cv2_img, wire_type)
    if table_cells is None:
        raise f'has_line 传递了一个不识别的值 {wire_type}'
    return table_cell_to_hot_data(table_cells)


def _img_to_handsontable(file, folder='image_src', wire_type='auto'):
    """
    image_src/aa.png
    """
    png_file = f'{folder}/{file}'
    cv2_img = cv2.imread(png_file)
    if cv2_img is None:
        raise f'文件 {png_file} 不存在'

    result = _to_handsontable(cv2_img, wire_type=wire_type)
    print(result)


if __name__ == '__main__':
    _img_to_handsontable(file='01.png', folder='image_src')
    pass
