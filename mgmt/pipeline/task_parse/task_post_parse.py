# from typing import Optional, List
#
# from common.utils import current_datetime
# from file_group.data_model import PageInfo
# from file_group.file_group import FileGroup
# from pipeline.pipeline_task import PipelineTask
# from logger import get_logger
#
# logger = get_logger(__name__)
#
#
# class TaskLayout(PipelineTask):
#     def __init__(self, file_group: FileGroup, **kwargs):
#         super().__init__(file_group, **kwargs)
#         self.skip_page_num = kwargs['skip_page_num'] if 'skip_page_num' in kwargs else []
#
#     def __call__(self, *args, **kwargs) -> Optional[str]:
#         pages: List[PageInfo] = self.file_group.get_all_pages()
#         for page in pages:
#             if page.page_num in self.skip_page_num:
#                 logger.debug(f'skip page={page.page_num}')
#                 continue
#
#             start_t = current_datetime()
#             err_msg = self._process_one_page(page)
#             self.record_log_page_type(start_t, page.page_num, err_msg)
#             if err_msg:
#                 return err_msg
#
#     def _process_one_page(self, page: PageInfo) -> Optional[str]:
#         """页面后处理阶段"""
#         # 文本字体分析
#         h_max, h_min = 0, 1e6
#         tmp = []
#         for e in page.elements:
#             if not e.text_height:
#                 continue
#             h_max = max(h_max, e.text_height)
#             h_min = min(h_min, e.text_height)
#             s_bbox = (e.bbox[2] - e.bbox[0]) * (e.bbox[3] - e.bbox[1])
#             tmp.append((e.text_height, s_bbox))
#
#         # histogram of text_height
#         group_num = 10
#         delta = (h_max - h_min) / group_num
#         text_height_range = []
#         for i in range(group_num):
#             text_height_range.append(h_min + delta * i)
#         #
#         histogram_height = [0 for _ in range(group_num)]
#         histogram_area = [0 for _ in range(group_num)]
#         for text_height, s_bbox in tmp:
#             group_idx = (text_height - h_min) // delta
#             histogram_height[group_idx] += 1
#             histogram_area[group_idx] += s_bbox
#
#         page.page_analysis = {
#             'text_height': text_height_range,
#             'histogram_height': histogram_height,
#             'histogram_area': histogram_area,
#         }
#
#         self.file_group.save_page_info(page)  # 持久化
#         self.file_group.save_page_info_init(page)
#         return None
