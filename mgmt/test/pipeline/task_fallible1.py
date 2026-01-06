from random import random
from typing import Optional

from common.utils import current_datetime
from file_group.file_group import FileGroup
from logger import get_logger
from pipeline.pipeline_task import PipelineTask

logger = get_logger(__name__)


class TaskFallible1(PipelineTask):
    """ 随机出错 task """

    def __init__(self, file_group: FileGroup, fail_ratio=0.7, **kwargs):
        super().__init__(file_group, **kwargs)
        self.fail_ratio = fail_ratio
        self.skip_page_num = kwargs['skip_page_num'] if 'skip_page_num' in kwargs else []

    def __call__(self, *args, **kwargs) -> Optional[str]:
        for page_num in range(1, self.file_group.meta.total_pages_num + 1):
            if page_num in self.skip_page_num:
                logger.debug(f'skip page={page_num}')
                continue

            start_t = current_datetime()
            err_msg = self._process_one_page(page_num)
            self.record_log_page_type(start_t, page_num, err_msg)
            if err_msg:
                return err_msg

    def _process_one_page(self, page_num) -> Optional[str]:
        if random() < self.fail_ratio:
            return f'page_num={page_num}, {type(self).__name__} exception'
