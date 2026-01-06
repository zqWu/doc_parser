import os
import shutil

import cv2
from pathlib import Path

from organizer.data_models import LayoutTree, TreeNode
from organizer.page_element_viewer import PageElementViewer, predict_label
from organizer.processor_hub import process_instances
from organizer.utils import crop_cv2_image
from predictor import Predictor

seq = 1


def remove_directory(directory_path):
    try:
        shutil.rmtree(directory_path)
        print(f"Directory '{directory_path}' successfully removed.")
    except Exception as e:
        print(f"Error while removing directory '{directory_path}': {e}")


def slice_bbox_and_save(node: TreeNode, full_cv2_img, save_dir):
    global seq
    crop_img_cv2 = crop_cv2_image(full_cv2_img, node.element.bbox)
    cv2.imwrite(save_dir + f"/{seq}.png", crop_img_cv2)
    seq = seq + 1


def pre_order_slice_image(node: TreeNode, full_cv2_img, save_dir):
    """把图片 切出来"""
    if node:
        if node.left:
            pre_order_slice_image(node.left, full_cv2_img, save_dir)
        slice_bbox_and_save(node, full_cv2_img, save_dir)
        if node.right:
            pre_order_slice_image(node.right, full_cv2_img, save_dir)


def _draw_bbox(image_path):
    print(f'draw bbox {image_path}')
    file_basename = os.path.basename(image_path)
    output_path = str(Path.joinpath(Path('output'), file_basename))

    img = cv2.imread(image_path)
    predictor = Predictor()
    instance = predictor(cv2_image=img)
    pe = process_instances("doclaynet", instance, img)
    viewer = PageElementViewer(img)
    last_img = viewer.process(pe)
    cv2.imwrite(output_path, last_img)


def test_draw_bbox():
    image_path = '../../test_images/weird3.png'
    _draw_bbox(image_path)


def test_draw_bbox_regression():
    image_folder = '../../test_images'
    for a_file in os.listdir(image_folder):
        file_path = str(Path.joinpath(Path(image_folder), a_file))
        if os.path.isfile(file_path):
            _draw_bbox(file_path)


def test_predict_label():
    image_path = '../../test_images/layout_9.png'
    img = cv2.imread(image_path)
    bbox_and_label = predict_label(img)
    print(bbox_and_label)


def test_split_file():
    image_path = '../../test_images/testcase_001.png'
    img = cv2.imread(image_path)

    predictor = Predictor()
    instance = predictor(cv2_image=img)
    page_elements = process_instances("doclaynet", instance, img)

    save_dir = 'slice'
    remove_directory(save_dir)
    os.makedirs(save_dir, exist_ok=True)

    layout_tree: LayoutTree = page_elements.layout_tree
    if layout_tree.header:
        pre_order_slice_image(layout_tree.header, img, save_dir)
    if layout_tree.content:
        for node in layout_tree.content:
            pre_order_slice_image(node, img, save_dir)
    if layout_tree.footer:
        pre_order_slice_image(layout_tree.footer, img, save_dir)
