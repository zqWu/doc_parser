import os
import os.path as path
import pathlib
import traceback

import cv2
import numpy as np

from table.table_api import table_to_html
from utils.utils_selenium import get_table_img


def _concat_two_image(cv2_img1, pil_img, save_path):
    # PIL.Image.Image -> cv2
    cv2_img2 = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

    # 把2张图片拼在一起, 构造一张大图, 把像素 copy进大图
    max_width = max(cv2_img1.shape[1], cv2_img2.shape[1])
    height = cv2_img1.shape[0] + cv2_img2.shape[0]
    final_img = np.zeros((height, max_width, 3), dtype=np.uint8)

    # 把像素 copy进大图
    current_y = 0
    final_img[current_y:current_y + cv2_img1.shape[0], 0:cv2_img1.shape[1], :] = cv2_img1
    current_y = cv2_img1.shape[0]
    final_img[current_y:current_y + cv2_img2.shape[0], 0:cv2_img2.shape[1], :] = cv2_img2

    cv2.imwrite(save_path, final_img)


def _img_to_html(file, folder='image_src', wire_type='auto'):
    """
    image_src/aa.png =>
    html/aa.png.html =>
    output/html_aa.png
    """
    try:
        curr_dir = pathlib.Path(__file__).resolve().parent

        png_file = f'{folder}/{file}'
        print(f'\n\n====== process file {png_file} =====')
        cv2_img = cv2.imread(png_file)
        if cv2_img is None:
            raise f'文件 {png_file} 不存在'

        result_wire_type, html = table_to_html(cv2_img, wire_type=wire_type)
        print(f'file {png_file}, result_wire_type={result_wire_type}')

        save_html = path.join(curr_dir, f'html/{file}.html')
        html_img = path.join(curr_dir, f'html_img/html_{file}')
        contrast_img = path.join(curr_dir, f'contrast/{file}')
        with open(save_html, 'wt') as f:
            f.write(html)
        table_image = get_table_img(save_html, save_path=html_img)
        _concat_two_image(cv2_img, table_image, save_path=contrast_img)
    except Exception as ex:
        print(f'失败: {folder}/{file}')
        traceback.print_exception(ex)


def test_html_all():
    folder = 'image_src'
    all_files = os.listdir(folder)
    for a_file in all_files:
        if a_file.endswith('.png'):
            _img_to_html(file=a_file, folder=folder)


if __name__ == '__main__':
    _img_to_html(file='08.png', folder='image_src')
    # _img_to_html(file='img_2.png', folder='image_src', wire_type='wireless')
    # test_html_all()
    pass
