from typing import Optional

import cv2
import numpy as np

from organizer import process_instances
from organizer.data_models import PageElement, TreeNode
from predictor import Predictor


class PageElementViewer:
    """展示 PageElement"""
    # 文本
    font_color = (0, 0, 255)
    font_scale = 0.7
    font_thick = 2
    font = cv2.FONT_HERSHEY_SIMPLEX
    # bbox
    bbox_color = (0, 0, 255)
    bbox_thick = 1
    # 分割线
    split_line_color = (255, 0, 0)
    split_line_thick = 3
    # 统计
    static_color = (0, 255, 0)
    static_alpha = 0.4

    def __init__(self, img):
        self.img = img

    def process(self, pe: PageElement):
        layout_tree = pe.layout_tree
        self._process_node(layout_tree.header, pe)
        for node in layout_tree.content:
            self._process_node(node, pe)
        self._process_node(layout_tree.footer, pe)

        self.process_split(pe)
        self.process_grid_statistics(pe)
        #
        return self.img

    def _process_node(self, node: TreeNode, pe: PageElement) -> None:
        """把 bbox + label + 处理顺序 画到图片上"""
        if node is None:
            return None

        # 先序遍历: left.node -> 自身 -> right.node
        self._process_node(node.left, pe)

        # 对当前node的处理
        bbox = node.element.bbox
        label = node.element.label
        self.cv2_draw_bbox_and_text(bbox, f'{node.seq}_{label}')
        # 对当前node的处理: 结束

        self._process_node(node.right, pe)

    def cv2_draw_bbox_and_text(self, bbox, text):
        # bbox
        left_top = (bbox[0], bbox[1])
        right_bottom = (bbox[2], bbox[3])
        cv2.rectangle(self.img, left_top, right_bottom, self.bbox_color, self.bbox_thick)
        # seq_label
        (w, h), _ = cv2.getTextSize(text, self.font, self.font_scale, self.font_thick)
        left, top = left_top
        cv2.putText(self.img,
                    text,
                    (left + 1, top + h + 1),
                    self.font,
                    self.font_scale,
                    self.font_color,
                    self.font_thick)

    def process_split(self, pe):
        """把对页面的划分, 画到图片上"""
        if pe.layout_grid_line is None:
            return

        for idx, a_line in enumerate(pe.layout_grid_line):
            left, top, right, bottom = a_line
            cv2.putText(self.img, str(idx + 1),
                        (left, top),
                        self.font,
                        self.font_scale,
                        self.split_line_color,
                        self.font_thick)

            cv2.line(self.img,
                     (left, top),
                     (right, bottom),
                     self.split_line_color,
                     self.split_line_thick)

    def process_grid_statistics(self, pe):
        if pe.layout_statistics is None:
            return

        overlay = self.img.copy()

        x_min, y_min, x_grid, y_grid, x_max, y_max, x_stride, y_stride = pe.layout_statistics
        # 画 x 方向的统计
        for idx, count_num in enumerate(x_grid):
            if count_num > 0:
                left = x_min + idx * x_stride
                top = y_min
                right = left + x_stride
                bottom = top + y_stride * count_num
                cv2.rectangle(overlay, (left, top), (right, bottom), self.static_color, -1)

        # 画 y 方向的统计
        for idx, count_num in enumerate(y_grid):
            if count_num > 0:
                left = x_min
                top = y_min + idx * y_stride
                right = left + count_num * y_stride
                bottom = top + y_stride
                cv2.rectangle(overlay, (left, top), (right, bottom), self.static_color, -1)

        image_new = cv2.addWeighted(overlay, self.static_alpha, self.img, 1 - self.static_alpha, 0)
        self.img = image_new


def view_layout(img, predictor: Predictor):
    instance = predictor(cv2_image=img)
    pe = process_instances("doclaynet", instance, img)
    viewer = PageElementViewer(img)
    last_img = viewer.process(pe)
    return last_img


def view_layout_from_bytes(img_bytes, predictor: Predictor):
    image_np = np.frombuffer(img_bytes, np.uint8)
    img_np = cv2.imdecode(image_np, cv2.IMREAD_COLOR)
    last_img = view_layout(img_np, predictor)
    # to bytes
    h, w, _ = last_img.shape
    is_success, im_buf_arr = cv2.imencode(".png", last_img)
    byte_im = im_buf_arr.tobytes()
    return byte_im


def predict_label(img, predictor: Optional[Predictor] = None):
    """这个方法有用在 自动标注方面
    :param img: cv2_image or bytes
    :param predictor: predictor, 不传递怎new一个
    :return dict
    """
    if isinstance(img, bytes):
        # 需要 byte -> image
        image_np = np.frombuffer(img, np.uint8)
        img = cv2.imdecode(image_np, cv2.IMREAD_COLOR)

    if predictor is None:
        predictor = Predictor()

    instance = predictor(cv2_image=img)
    pe = process_instances("doclaynet", instance, img)
    h, w, _ = img.shape
    result = {"img_width": w, "img_height": h, "elements": []}
    for idx in pe.ele_keep:
        ele = pe.raw_input[idx]
        result["elements"].append({
            "bbox": ele.bbox,
            "label": ele.label,
            "score": float(ele.score),
        })
    return result
