import logging
import uuid
from typing import List

from paddleocr import PaddleOCR

from api.ocr_api import OcrAPI, OcrResult, OcrRow
from api.ocr_utils import (
    add_white_border,
    get_cv2_image_w_h,
    save_cv2_as_png,
    save_text,
    current_date,
    current_time
)
from models import local_model_path
from project_root_dir import relative_path_in_root

logging.getLogger('ppocr').setLevel(logging.ERROR)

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


class PpocrApi(OcrAPI):
    _border_size = 10  # 添加border的尺寸
    _low_score_threshold = 0.8  # 低分阈值, 低于此阈值会被记录
    _label = '_ppocr_'

    def get_name(self) -> str:
        return self.__class__.__name__

    def process(self, cv2_img) -> OcrResult:
        border_cv2 = self._preprocess(cv2_img)
        x: OcrResult = self._detection_and_recognition(border_cv2)
        self._post_process(cv2_img, x)
        return x

    def _post_process(self, cv2_img, x: OcrResult):
        """使用 ocr进行记录"""
        # 记录错误/低分图片
        self._record_error_or_low_score(cv2_img, x, self._low_score_threshold)

        # 修正坐标, 因为 增加了 border
        w, h = get_cv2_image_w_h(cv2_img)
        for a_row in x.rows:
            bbox: List = a_row.bbox
            left = bbox[0] - self._border_size
            top = bbox[1] - self._border_size
            right = min(bbox[2] - self._border_size, w)
            bottom = min(bbox[3] - self._border_size, h)
            a_row.bbox = [left, top, right, bottom]

    def _preprocess(self, cv2_img):
        """预处理"""
        # 加边框
        cv2_img = add_white_border(cv2_img, border_size=self._border_size)
        return cv2_img

    def _unique_file_name_no_suffix(self):
        # yyyy_mm_dd_HH_mm_ss_ppocr_uuid
        a_id = (current_date() + '_' + current_time()
                + self._label
                + str(uuid.uuid4()).replace('-', '_')
                )
        return a_id

    @staticmethod
    def _detection_and_recognition(cv2_img) -> OcrResult:
        """ppocr 文本检测 & 识别"""
        err_msg = None
        rows: List = []
        try:
            result = engine.ocr(cv2_img, cls=True, det=True)
            if result is not None and len(result) == 1:
                x: List = result[0]
                for e in x:
                    #
                    p1, p2, p3, p4 = e[0]
                    x_s = [p1[0], p2[0], p3[0], p4[0]]
                    y_s = [p1[1], p2[1], p3[1], p4[1]]
                    bbox = [min(x_s), min(y_s), max(x_s), max(y_s)]
                    #
                    text, score = e[1]
                    a_row = OcrRow(bbox=bbox, text=text, score=score)
                    rows.append(a_row)
        except Exception as ex:
            err_msg = f'ppocr detection_and_recognition error: {ex}'
        #
        return OcrResult(err_msg=err_msg, rows=rows)

    def _record_error_or_low_score(self, cv2_img, x: OcrResult, low_score: float) -> None:
        """记录错误 / 低分"""
        if not x:
            return

        # error case
        if x.err_msg:
            file_name = self._unique_file_name_no_suffix()
            save_cv2_as_png(cv2_img, relative_path_in_root(f'test/error_case/{file_name}.png'))
            save_text(x.err_msg, relative_path_in_root(f'test/error_case/{file_name}.txt'))
            return

        # low score
        if x.rows is not None:
            file_name = self._unique_file_name_no_suffix()
            for a_row in x.rows:
                if a_row.score <= low_score:
                    file_path = relative_path_in_root(f'test/low_score/{file_name}.png')
                    save_cv2_as_png(cv2_img, file_path)
                    return

        # other case, 无需记录
