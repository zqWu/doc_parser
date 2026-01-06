import json
from typing import Optional

from common.utils import current_datetime
from file_group.data_model import dataclass_list_to_str
from file_group.file_group import FileGroup
from logger import get_logger
from pipeline.pipeline_task import PipelineTask
from pipeline.task_translate.extract_chunk import TaskTranslateChunk

logger = get_logger(__name__)


class TaskTranslate(PipelineTask):
    """
    得到所有 semantic block 的 文本
    """
    _delimiter = '\n\n__chunk_delimiter__\n\n'

    def __init__(self, file_group: FileGroup, **kwargs):
        super().__init__(file_group, **kwargs)
        self.extract_chunk = TaskTranslateChunk(file_group)

    def __call__(self, *args, **kwargs) -> Optional[str]:
        err_msg, chunk_list = self.extract_chunk.prepare_chunks()
        if err_msg:
            return err_msg

        # chunk
        chunk_str = dataclass_list_to_str(chunk_list)
        self.file_group.save_chunks(chunk_str)
        # markdown
        txt_blocks = [chunk.content for chunk in chunk_list]
        self.file_group.save_doc_markdown(self._delimiter.join(txt_blocks))
        # meta
        self.file_group.meta.md_ready_at = current_datetime()
        self.file_group.save_meta()
        return None
