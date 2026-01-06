import math

import cv2
import numpy as np

from data_model import Bbox


def draw_polylines(cv2_img, polygon, is_closed=True, color=(0, 0, 255), thickness=1):
    dots = []
    for i in range(0, len(polygon), 2):
        x = int(polygon[i])
        y = int(polygon[i + 1])
        dots.append([x, y])
    pts = np.array(dots, dtype=np.int32)
    cv2.polylines(cv2_img, [pts], is_closed, color, thickness)


def draw_bbox(cv2_img, bbox: Bbox, color=(0, 0, 255), fill=False):
    left_top = (math.floor(bbox.left), math.floor(bbox.top))
    right_btm = (math.floor(bbox.right), math.floor(bbox.bottom))
    thickness = 1
    # color = (0, 0, 255)  # BGR
    if fill:
        cv2.rectangle(cv2_img, left_top, right_btm, color, -1)
    else:
        cv2.rectangle(cv2_img, left_top, right_btm, color, thickness)


def put_text(img, text, left_top):
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 1
    color = (255, 255, 0)  # BGR
    thickness = 1

    # left_btm 是字体的 left_btm位置
    (w, h), _ = cv2.getTextSize(text, font, font_scale, thickness)  # 得到文本的 w, h
    left, top = left_top
    left_top2 = (left, top + h)

    return cv2.putText(img, text, left_top2, font, font_scale, color, thickness, cv2.LINE_AA)
