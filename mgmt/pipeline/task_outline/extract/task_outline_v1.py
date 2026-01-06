from typing import Optional

from file_group.file_group import FileGroup
from logger import get_logger
from pipeline.pipeline_task import PipelineTask
from pipeline.task_outline.extract.llm_adapter_outline_v1 import LlmAdapterOutlineV1
from pipeline.task_outline.extract.outline_utils import element_may_have_outline

logger = get_logger(__name__)


class TaskOutlineV1(PipelineTask):
    """此任务的目标是整理 目录结构信息
    提取 章信息
    """

    def __init__(self, file_group: FileGroup, **kwargs):
        super().__init__(file_group, **kwargs)
        self.llm_adapter = LlmAdapterOutlineV1(**kwargs)

    def __call__(self, *args, **kwargs) -> Optional[str]:
        if not self.file_group.get_all_pages():
            return None

        count = 0
        outline_list = []
        for page in self.file_group.get_all_pages():
            if page.elements:
                for ele in page.elements:
                    if element_may_have_outline(ele):
                        if count > 0 and count % 10 == 0:
                            logger.debug(f'process count: {count}, page: {page.page_num}')
                        count += 1

                        kwargs = {'page': page, 'ele': ele, }
                        err_msg, outline_info = self.llm_adapter(*args, **kwargs)
                        if err_msg:
                            # 出错仍然继续 task
                            logger.error(
                                f'outline出错, {err_msg}, page={page.page_num}, ele_id={ele.id}, doc_id={self.file_group.meta.doc_id}')
                        elif outline_info:
                            outline_list.append(outline_info)

        outline_list.sort(key=lambda e: e.trace_page_num * 1000 + e.trace_element_seq)
        # 所有页面完成之后, 进行持久化
        self.file_group.set_outline(outline_list)
