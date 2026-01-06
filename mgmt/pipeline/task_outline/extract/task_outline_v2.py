from typing import Optional, List

from file_group.data_model import OutlineInfo
from file_group.file_group import FileGroup
from logger import get_logger
from pipeline.pipeline_task import PipelineTask
from pipeline.task_outline.extract.llm_adapter_outline_v2 import LlmAdapterOutlineV2

logger = get_logger(__name__)


class TaskOutlineV2(PipelineTask):
    """此任务的目标是整理 目录结构信息
    提取 章信息
    """

    def __init__(self, file_group: FileGroup, **kwargs):
        super().__init__(file_group, **kwargs)
        self.llm_adapter = LlmAdapterOutlineV2(**kwargs)

    def __call__(self, *args, **kwargs) -> Optional[str]:
        pages = self.file_group.get_all_pages()
        if not pages:
            return None

        kwargs = {'pages': pages}
        result_list: List[(str, OutlineInfo)] = self.llm_adapter(*args, **kwargs)
        outline_list = []
        for item in result_list:
            err_msg, outline = item['err_msg'], item['data']
            if err_msg:
                logger.error(f'outline error {err_msg}')
            elif outline:
                outline_list.append(outline)
        # sort
        outline_list.sort(key=lambda e: e.trace_page_num * 1000 + e.trace_element_seq)
        # 所有页面完成之后, 进行持久化
        self.file_group.set_outline(outline_list)
