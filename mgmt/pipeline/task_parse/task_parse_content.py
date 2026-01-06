import traceback
from typing import List, Optional

from common.utils import current_datetime, crop_cv2_image
from ext_api import LayoutAPI, OcrAPI, TableAPI, FormulaAPI
from file_group.data_model import BboxElement, PageInfo, TableContent
from file_group.file_group import FileGroup
from logger import get_logger
from pipeline.data_model import BboxLabel
from pipeline.pipeline_task import PipelineTask

logger = get_logger(__name__)
layout_api = LayoutAPI()

text_labels = [
    BboxLabel.Caption.value,
    BboxLabel.Footnote.value,
    BboxLabel.ListItem.value,
    BboxLabel.PageFooter.value,
    BboxLabel.PageHeader.value,
    BboxLabel.SectionHeader.value,
    BboxLabel.Text.value,
    BboxLabel.Title.value,
]

ocr_api = OcrAPI()
table_api = TableAPI()
formula_api = FormulaAPI()


def _parse_text(cv2_image):
    text, score = ocr_api.parse_image(cv2_image)
    # (text, h_max, h_min), score = ocr_api.parse_image(cv2_image)
    return text, score


def _parse_table(cv2_image) -> (dict, float):
    content, score = table_api.parse_image(cv2_image)
    return content, score


def _parse_formula(cv2_image):
    content, score = formula_api.parse_image(cv2_image)
    return content, score


class TaskParseContent(PipelineTask):
    """ 检测 bbox内部数据
    写文件操作(同时内存):
        按页操作日志
        update pages: [ PageInfo ]
            - elements.content
            - elements.score
        生成 page_json_init.json

    TODO, 使用队列解决, 避免顺序执行
    """

    def __init__(self, file_group: FileGroup, **kwargs):
        super().__init__(file_group, **kwargs)
        self.skip_page_num = kwargs['skip_page_num'] if 'skip_page_num' in kwargs else []

    def __call__(self, *args, **kwargs) -> Optional[str]:
        pages = self.file_group.get_all_pages()
        for page in pages:
            if page.page_num in self.skip_page_num:
                logger.debug(f'skip page={page.page_num}')
                continue

            start_t = current_datetime()
            err_msg = self._process_one_page(page)
            self.record_log_page_type(start_t, page.page_num, err_msg)
            if err_msg:
                return err_msg

    def _process_one_page(self, page: PageInfo) -> Optional[str]:
        """
        处理单页: 解析各个 bbox部分图片
        成功: 更新file_group + 持久化信息
        识别: 错误日志
        """
        meta = self.file_group.meta
        if page.page_num % 10 == 0:
            logger.debug(f'处理 page_num={page.page_num}')

        # parse 单页
        page_cv2_image = self.file_group.load_page_cv2_image(page.page_num)
        elements: List[BboxElement] = page.elements
        if not elements:
            return

        # 处理 所有的 elements
        for ele in elements:
            if ele.ignore:
                continue
            # logger.debug(f'处理 page_num={page.page_num}/{meta.total_pages_no}, seq={ele.seq}')
            bbox_cv2_image = crop_cv2_image(page_cv2_image, ele.bbox)
            content, recognition_score, err_msg = None, 0, None
            text_height = None
            try:
                if ele.label in text_labels:
                    content, recognition_score = _parse_text(bbox_cv2_image)
                    # content, recognition_score, text_height, _ = _parse_text(bbox_cv2_image)
                elif ele.label == BboxLabel.Table.value:
                    content, recognition_score = _parse_table(bbox_cv2_image)
                    if content is None:
                        # 补救措施: 表格未识别成功, 按照文本进行识别, 设置 recognition_score=0
                        ele.label = BboxLabel.Text.value
                        content, _ = ocr_api.parse_image(bbox_cv2_image)
                        recognition_score = 0.0
                    else:
                        content = TableContent.deserialize_from_str_or_dict(content)
                elif ele.label == BboxLabel.Formula.value:
                    content, recognition_score = _parse_formula(bbox_cv2_image)
                elif ele.label == BboxLabel.Picture.value:
                    """ TODO figure的detection 目前还存在问题, 只能把 picture直接丢给 figureAPI """
                    pass
                else:
                    logger.error(f'遗漏 label={ele.label}')
            except Exception as ex:
                err_msg = f'fail: doc={meta.source_doc_name}, page={page.page_num}, doc_id={meta.doc_id}, ex={ex}'
                logger.error(err_msg)
                traceback.print_exc()
                return err_msg

            # 更新 file_group + 持久化
            ele.content = content
            # ele.text_height = text_height
            ele.score = f'{min(float(ele.score), recognition_score):.2f}'

        # self._post_analysis(page)
        self.file_group.save_page_info(page)  # 持久化
        self.file_group.save_page_info_init(page)

    def _parse_figure(self, ele: BboxElement, page_cv2_image):
        raise '_parse_figure TODO'

    def _save_image_get_url(self, ele: BboxElement, page_cv2_image):
        raise 'TODO'

    @staticmethod
    def _post_analysis(page: PageInfo):
        """页面后处理阶段"""
        # 文本字体分析
        h_max, h_min = 0, 1e6
        tmp = []
        for e in page.elements:
            if not e.text_height:
                continue
            h_max = max(h_max, e.text_height)
            h_min = min(h_min, e.text_height)
            s_bbox = (e.bbox[2] - e.bbox[0]) * (e.bbox[3] - e.bbox[1])
            tmp.append((e.text_height, s_bbox))

        h_range = h_max - h_min

        # histogram of text_height
        group_num = 5
        delta = (h_max - h_min) / group_num
        delta = max(delta, h_min / 10)  # delta == 0
        text_height_range = []
        for i in range(group_num):
            text_height_range.append(h_min + delta * i)
        #
        histogram_height = [0 for _ in range(group_num)]
        histogram_area = [0 for _ in range(group_num)]
        for text_height, s_bbox in tmp:
            group_idx = int((text_height - h_min + delta - 1) // delta)
            group_idx = group_num - 1 if group_idx == group_num else group_idx
            histogram_height[group_idx] += 1
            histogram_area[group_idx] += s_bbox

        page.page_analysis = {
            'text_height': text_height_range,
            'histogram_height': histogram_height,
            'histogram_area': histogram_area,
        }
