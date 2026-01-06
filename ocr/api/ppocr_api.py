import logging
from typing import List, Optional
import cv2
import numpy as np
from paddleocr import PaddleOCR
from models import local_model_path


"""
!本文件弃用! 2024-03-27, 一个月内未报错就删除
!本文件弃用! 2024-03-27, 一个月内未报错就删除
!本文件弃用! 2024-03-27, 一个月内未报错就删除
!本文件弃用! 2024-03-27, 一个月内未报错就删除
"""
engine = PaddleOCR(
    use_angle_cls=False,  # 是否使用方向分类器
    lang='ch',
    use_gpu=True,
    det_db_unclip_ratio=1.4,  # 与文字边缘识别相关
    debug=False,
    show_log=True,  # False,
    use_mp=True,  # 是否开启多进程预测 | false
    total_process_num=1,  # 多进程数
    ocr_version='PP-OCRv4',
    cls_model_dir=local_model_path('cls_model_dir'),  # 文本方向分类
    det_model_dir=local_model_path('det_model_dir'),  # 文本检测
    rec_model_dir=local_model_path('rec_model_dir'),  # 文本识别,
    # rec_model_dir=local_model_path('ch_PP-OCRv4_rec_server_infer'),  # 文本识别, server版本, 需要 gpu/cudnn
)
"""
一些使用经验:
1. 使用 ppocr 获取文本高度, 目前看来不靠谱. 
   同样字体大小, 获取的高度 20, 21, 26, 差别较大. 
   除非使用额外的处理逻辑
   
2. 为了检测的准确性, 在原始图片上增加边框, 再 dec + rec, 效果要好很多很多. 
   感谢 朱羽尘 的好点子

3. 使用 ch_PP-OCRv4_rec_server_infer (server端识别模型) 比默认的模型在识别上效果更好

"""

logging.getLogger('ppocr').setLevel(logging.ERROR)


# 参数说明 https://github.com/PaddlePaddle/PaddleOCR/blob/release/2.7/doc/doc_ch/inference_args.md

def _single_line_cn(img) -> (str, float):
    """单行文本识别
    :return (height, text_content, score)
    """
    result = engine.ocr(img, cls=True, det=False)  # list
    if not isinstance(result, list) or len(result) != 1:
        return None, None

    ele_0 = result[0]  # list
    if len(ele_0) != 1:
        return None, None

    txt, credential = ele_0[0]
    return txt, credential


def _is_text_same_line(l1_top, l1_btm, l2_top, l2_btm):
    """判断2个文本是否在同一行"""
    # case1: l1 contain l2 in height
    if l1_top <= l2_top and l1_btm >= l2_btm:
        return True

    # case2: l2 contain l1 in height
    if l2_top <= l1_top and l2_btm >= l1_btm:
        return True

    # 共同的部分 > 各自的 1/2
    common_h = min(l1_btm, l2_btm) - max(l1_top, l2_top)
    l1_height = l1_btm - l1_top
    l2_height = l2_btm - l2_top
    if (common_h / l1_height > 0.5) and (common_h / l2_height > 0.5):
        return True
    return False


def _multi_lines_cn(img) -> (str, float, int, float):
    """多行文本识别, det=True
    :return (str_content, score, line_num, h_max, h_min)
    """
    result = engine.ocr(img, cls=True, det=True)
    txt_concat = ''
    last_y_min, last_y_max = -1, -1
    min_credential = 1
    line_count = 0
    total_height = 0
    for idx in range(len(result)):
        res = result[idx]
        if res is not None:
            for line in res:
                p1, p2, p3, p4 = line[0]
                text, score = line[1]
                line_y_min = min(p1[1], p2[1], p3[1], p4[1])
                line_y_max = max(p1[1], p2[1], p3[1], p4[1])
                min_credential = min(score, min_credential)

                if last_y_max == -1:
                    """第一个文本"""
                    txt_concat += text
                    line_count += 1
                    total_height += line_y_max - line_y_min
                else:
                    """ 后续文本, 需要判断是否在同一行 """
                    if _is_text_same_line(last_y_min, last_y_max, line_y_min, line_y_max):
                        txt_concat += text
                    else:
                        txt_concat += '\n' + text
                        line_count += 1
                        total_height += line_y_max - line_y_min
                last_y_min, last_y_max = line_y_min, line_y_max

    return txt_concat, min_credential, line_count, total_height


def det_and_extra(cv2_img) -> Optional[List]:
    """完整检测"""

    # def add_border_to_image(_cv2_img, border_size=10):
    #     """生成边界填充"""
    #     return cv2.copyMakeBorder(_cv2_img,
    #                               border_size,
    #                               border_size,
    #                               border_size,
    #                               border_size,
    #                               cv2.BORDER_CONSTANT,
    #                               value=(255, 255, 255))

    # cv2_img = add_border_to_image(cv2_img)
    result = engine.ocr(cv2_img, cls=True, det=True)
    if result is None or len(result) == 0:
        return None
    if len(result) == 1:
        return result[0]
    return None


def extract_words_in_image(img) -> (str, float, float):
    """
    单行文本 det=False准
    多行时 det=True准
    目前策略: 先按照单行, 如果失败, 则按照多行处理
    :return (content, score, h_max, h_min)
    """
    height, _, _ = img.shape
    assert isinstance(img, (np.ndarray, list, str, bytes))
    txt1, score1 = _single_line_cn(img)
    txt2, score2, line_count2, total_height = _multi_lines_cn(img)
    avg_height = total_height / line_count2 if line_count2 > 0 else height
    if score1 > score2:
        return txt1, score1, height
    else:
        if line_count2 > 1:  # 确实有多行文本
            return txt2, score2, avg_height

        if txt1 == txt2:  # 两者判断一致
            return txt2, score2, avg_height

        if line_count2 == 0:  # 多行文本没内容
            return txt2, score2, avg_height

        # 多行文本分高, 结果有单行文本。这种情况下, 多行文本可能忽略一些东西
        if score2 - score1 < 0.05:
            return txt1, score1, height
        return txt2, score2, avg_height
