from typing import List

import cv2
import matplotlib.image as mpimg
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from cv2_utils import draw_polylines, draw_bbox
from data_model import ObjectInstance
from table.wired_table import polygons_to_non_overlap_bbox

"""这里的方法仅供 debug使用"""


def get_image_dpi(img_path):
    try:
        with Image.open(img_path) as img:
            dpi = img.info.get('dpi')
            # dpi=(dpi_h, dpi_w)
            return int(dpi[0])
    except Exception as e:
        print(f"Error occurred: {e}")
        return None


def img_draw_grid(img_path):
    img = mpimg.imread(img_path)

    # 获取图片的信息
    H, W, C = img.shape
    dpi = get_image_dpi(img_path)
    if dpi is None:
        dpi = 100
    height_inch = H / dpi + 0.2
    width_inch = W / dpi + 0.2

    # Create a figure and axis
    fig, ax = plt.subplots()
    fig.set_dpi(dpi)
    fig.set_figwidth(width_inch)
    fig.set_figheight(height_inch)

    # Display the image
    ax.imshow(img)

    # Add a grid
    ax.grid(True, linestyle='--', linewidth=0.5, color='red')

    # Set grid density to every 100 pixels
    ax.set_xticks(np.arange(0, img.shape[1], 50))
    plt.xticks(rotation=50)
    ax.set_yticks(np.arange(0, img.shape[0], 50))

    # Save the figure as PNG
    plt.savefig('output/step0_grid.png', dpi=dpi)


def lined_img_add_polygon(img_path, color=(0, 0, 255)):
    from table.wired_table import parse_table_structure
    img = cv2.imread(img_path)
    result = parse_table_structure(img)
    polygons = result['polygons']
    for idx in range(polygons.shape[0]):
        polygon = polygons[idx]
        draw_polylines(img, polygon, color=color)
    cv2.imwrite('output/step1_polygon.png', img)


def img_add_bbox(img_path, color=(0, 0, 255)):
    from table.wired_table import parse_table_structure
    cv2_img = cv2.imread(img_path)
    result = parse_table_structure(cv2_img)
    polygons = result['polygons']
    bbox_list = polygons_to_non_overlap_bbox(cv2_img, polygons)
    for bbox in bbox_list:
        draw_bbox(cv2_img, bbox, color=color)
    cv2.imwrite('output/step2_bbox.png', cv2_img)


def wireless_img_draw_label(img_path, label, saved_file):
    from table.wireless_table.tatr_reference import parse_table_structure
    img = cv2.imread(img_path)
    objects: List[ObjectInstance] = parse_table_structure(img)
    rows = [e for e in objects if e.label == label]
    for ele in rows:
        bbox = ele.bbox
        draw_bbox(img, bbox)
    cv2.imwrite(saved_file, img)


def wireless_img_draw_rows(img_path):
    wireless_img_draw_label(img_path, label='table row', saved_file='output/step1_row.png')


def wireless_img_draw_column(img_path):
    wireless_img_draw_label(img_path, label='table column', saved_file='output/step2_column.png')


def wireless_img_draw_span(img_path):
    wireless_img_draw_label(img_path, label='table spanning cell', saved_file='output/step3_span.png')
