from pathlib import Path
from typing import Optional

import cv2
import numpy as np
from fitz import fitz

from common.utils import cv2_image_to_image_byte, current_datetime
from file_group.data_model import PageInfo
from file_group.file_group import FileGroup
from logger import get_logger
from pipeline.pipeline_task import PipelineTask

logger = get_logger(__name__)


def fitz_page_to_png_byte(fitz_page, dpi=200):
    """fitz_page => png bytes
    :param fitz_page: fitz page
    :param dpi: 生成的图片 dpi, 200一般是扫描件dpi, 一般低于100 会不够清晰
    !!! 实验检测: 160dpi会出现误判
    """
    # 渲染页面为图像
    pix = fitz_page.get_pixmap(dpi=dpi)
    # 将 pix 转换为 numpy 数组
    img_arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape((pix.height, pix.width, pix.n))
    # 将 numpy 数组转换为 OpenCV 图像对象
    cv2_image = cv2.cvtColor(img_arr, cv2.COLOR_BGR2RGB)  # OpenCV 默认使用 BGR 格式，需要转换为 RGB 格式
    # page -> cv2_image
    png_bytes = cv2_image_to_image_byte(cv2_image)
    return png_bytes


class TaskSplitPage(PipelineTask):
    """ 把文档分成一页一页的图片
    更新 file_group 信息 - meta.total_pages_num

    写文件操作(同时内存):
        按页操作日志
        file_group.meta
        保存页面图片
        初步的 pages: [ PageInfo ]
            - doc_id
            - page_num
            - url
    """

    def __init__(self, file_group: FileGroup, **kwargs):
        super().__init__(file_group, **kwargs)
        self.skip_page_num = kwargs['skip_page_num'] if 'skip_page_num' in kwargs else []

    def __call__(self, *args, **kwargs) -> Optional[str]:
        meta = self.file_group.meta
        suffix_name = Path(meta.source_doc_name).suffix

        err_msg = None
        if suffix_name.endswith('.pdf'):
            err_msg = self._doc_is_pdf()
        else:
            self._doc_is_image()
        return err_msg

    def _doc_is_image(self):
        start_t = current_datetime()

        # save meta
        self.file_group.meta.total_pages_num = 1
        self.file_group.meta.updated_at = current_datetime()
        self.file_group.save_meta()

        # save page image & page_info
        img_bytes = self.file_group.load_source_doc()
        self._process_image_byte(page_num=1, page_image_bytes=img_bytes)

        # 记录日志
        self.record_log_page_type(start_t, page_num=1, err_msg=None)

    def _doc_is_pdf(self) -> Optional[str]:
        """
        处理pdf
        :return: 错误原因
        """
        pdf_bytes = self.file_group.load_source_doc()
        fitz_doc = fitz.open(stream=pdf_bytes, filetype='pdf')
        total_pages_no = fitz_doc.page_count
        # meta
        self.file_group.meta.total_pages_num = total_pages_no
        self.file_group.meta.updated_at = current_datetime()
        self.file_group.save_meta()

        for page_num in range(1, total_pages_no + 1):
            if page_num in self.skip_page_num:
                logger.debug(f'skip page={page_num}')
                continue

            start_t = current_datetime()
            page = fitz_doc.load_page(page_num - 1)
            err_msg = self._process_one_pdf_page(page, page_num)
            self.record_log_page_type(start_t, page_num, err_msg)
            if err_msg:
                return err_msg

    def _process_one_pdf_page(self, page, page_num) -> Optional[str]:
        """
        处理单页: pdf page -> png
        成功: 持久化图片
        识别: 错误日志
        """
        png_bytes = fitz_page_to_png_byte(page)
        if png_bytes:
            # save page image & page_info
            self._process_image_byte(page_num, png_bytes)
        else:
            return f'处理pdf, split_page:: 失败, page_num={page_num}'

    def _process_image_byte(self, page_num, page_image_bytes):
        """保存一页的图片, 以及 对应的 page_info"""
        _img_url = self.file_group.save_page_img_file(page_num, page_image_bytes)

        curr_dt = current_datetime()

        page_info = PageInfo(
            doc_id=self.file_group.meta.doc_id,
            page_num=page_num,
            img_width=-1,
            img_height=-1,
            url=_img_url,
            created_at=curr_dt,  # 这里创建的 page_info 并不完全, 后续可以更新 created_at时间
            updated_at=curr_dt,
            elements=None,
        )
        self.file_group.save_page_info(page_info)  # 更新持久化
