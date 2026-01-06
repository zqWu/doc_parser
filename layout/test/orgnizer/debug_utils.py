import os
import shutil

import cv2
from pathlib import Path

from organizer.data_models import LayoutTree, TreeNode
from organizer.page_element_viewer import PageElementViewer, predict_label
from organizer.processor_hub import process_instances
from organizer.utils import crop_cv2_image
from predictor import Predictor
from project_root_dir import relative_path_in_root

seq = 1


def remove_directory(directory_path):
    try:
        shutil.rmtree(directory_path)
        print(f"Directory '{directory_path}' successfully removed.")
    except Exception as e:
        print(f"Error while removing directory '{directory_path}': {e}")


def _slice_bbox_and_save(node: TreeNode, full_cv2_img, save_dir):
    global seq
    crop_img_cv2 = crop_cv2_image(full_cv2_img, node.element.bbox)
    cv2.imwrite(save_dir + f"/{seq}.png", crop_img_cv2)
    seq = seq + 1


def _pre_order_slice_image(node: TreeNode, full_cv2_img, save_dir):
    """把图片 切出来"""
    if node:
        if node.left:
            _pre_order_slice_image(node.left, full_cv2_img, save_dir)
        _slice_bbox_and_save(node, full_cv2_img, save_dir)
        if node.right:
            _pre_order_slice_image(node.right, full_cv2_img, save_dir)


def test_predict_label():
    """打印 [ {bbox, label, score} ], 非可视化, 开发使用的工具 """
    image_path = relative_path_in_root('test_images/layout_9.png')
    img = cv2.imread(image_path)
    bbox_and_label = predict_label(img)
    print(bbox_and_label)


def test_split_file():
    """图片切片(把 表格/公式 切出来), 用于后续子任务的分析. 开发 + debug工具"""
    image_path = relative_path_in_root('test_images/testcase_001.png')
    img = cv2.imread(image_path)

    predictor = Predictor()
    instance = predictor(cv2_image=img)
    page_elements = process_instances("doclaynet", instance, img)

    save_dir = 'slice'
    remove_directory(save_dir)
    os.makedirs(save_dir, exist_ok=True)

    layout_tree: LayoutTree = page_elements.layout_tree
    if layout_tree.header:
        _pre_order_slice_image(layout_tree.header, img, save_dir)
    if layout_tree.content:
        for node in layout_tree.content:
            _pre_order_slice_image(node, img, save_dir)
    if layout_tree.footer:
        _pre_order_slice_image(layout_tree.footer, img, save_dir)
