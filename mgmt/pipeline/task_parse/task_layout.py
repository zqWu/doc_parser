import json
from typing import Optional, List

from common.utils import current_datetime, cv2_image_to_image_byte, crop_cv2_image, cv2_image_to_png_bytes
from ext_api import LayoutAPI
from file_group.data_model import PageInfo, BboxElement
from file_group.file_group import FileGroup
from logger import get_logger
from pipeline.data_model import BboxLabel
from pipeline.pipeline_task import PipelineTask
from pipeline.task_parse.page_element_viewer import PageElementViewer

logger = get_logger(__name__)

layout_api = LayoutAPI()


class TaskLayout(PipelineTask):
    """ 布局检测, 更新 pages: [ PageInfo ]
    写文件操作(同时内存):
        按页操作日志
        保存页面layout图片, 这个是个可选操作, 目前打开
        update pages: [ PageInfo ]
            - img_width
            - img_height
            - elements
    """

    def __init__(self, file_group: FileGroup, **kwargs):
        super().__init__(file_group, **kwargs)
        self.skip_page_num = kwargs['skip_page_num'] if 'skip_page_num' in kwargs else []
        # self.flag_split_image = kwargs['flag_split_image'] if 'flag_split_image' in kwargs else []
        self.flag_split_image = True

    def __call__(self, *args, **kwargs) -> Optional[str]:
        meta = self.file_group.meta

        for page_num in range(1, meta.total_pages_num + 1):
            if page_num in self.skip_page_num:
                logger.debug(f'skip page={page_num}')
                continue

            start_t = current_datetime()
            err_msg = self._layout_one_page(page_num)
            self.record_log_page_type(start_t, page_num, err_msg)
            if err_msg:
                return err_msg

    def _layout_one_page(self, page_num) -> Optional[str]:
        meta = self.file_group.meta
        doc_id = meta.doc_id
        cv2_image = self.file_group.load_page_cv2_image(page_num)
        #
        err_msg = None
        the_dict = None
        try:
            str_result, score = layout_api.parse_image(cv2_image)
            the_dict = json.loads(str_result)
        except Exception as ex:
            err_msg = f'layout fail: doc_name={meta.source_doc_name}, page_num={page_num}, doc_id={doc_id}, ex={ex}'

        # 如果出错, 则配置默认错误信息
        if err_msg is not None:
            return err_msg

        page_info: PageInfo = self.file_group.get_page_info(page_num)
        page_info.img_width = the_dict['img_width']
        page_info.img_height = the_dict['img_height']
        # str -> 对象
        page_info.elements = []
        for a_dict in the_dict['elements']:
            ele: BboxElement = BboxElement.deserialize_from_str_or_dict(a_dict)
            ele.page_num = page_num
            page_info.elements.append(ele)

        # 某些 element 需要切图
        if self.flag_split_image:
            labels_need_crop_image = [
                BboxLabel.Formula.value,
                BboxLabel.Picture.value,
                BboxLabel.Table.value,
            ]
            candidate_ele: List[BboxElement] = [e for e in page_info.elements if e.label in labels_need_crop_image]
            if candidate_ele:
                page_cv2_image = self.file_group.load_page_cv2_image(page_num)
                for ele in candidate_ele:
                    ele_cv2_image = crop_cv2_image(page_cv2_image, ele.bbox)
                    png_bytes = cv2_image_to_png_bytes(ele_cv2_image)
                    ele.image_url = self.file_group.save_page_element_img(page_num, ele.id, png_bytes)

        # page_info
        self.file_group.save_page_info(page_info)  # 更新持久化
        self._draw_layout(page_info, cv2_image)  # optional
        return err_msg

    def _draw_layout(self, page_info: PageInfo, cv2_image):
        """把layout画出来, optional"""
        viewer = PageElementViewer(cv2_image, page_info)
        viewer()
        png_bytes = cv2_image_to_image_byte(viewer.img)
        if png_bytes is not None:
            self.file_group.save_page_img_layout_file(page_info.page_num, png_bytes)  # 持久化
