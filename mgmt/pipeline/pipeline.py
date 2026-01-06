import os
import traceback
from typing import List, Optional

from common.utils import current_datetime
from file_group.data_model import TaskLog, LogType, ProcessStatus, PipelineLog
from file_group.file_group import FileGroup
from logger import get_logger
from pipeline.pipeline_log_utils import find_next_task_and_skip_page
from pipeline.pipeline_task import PipelineTask

from dotenv import load_dotenv

load_dotenv()
logger = get_logger(__name__)


class Pipeline:
    flag_debug = os.getenv('flag_debug') == '1'  # True | False
    flag_split_image = os.getenv('flag_split_image') == '1'  # True | False

    def __init__(self, file_group: FileGroup, tasks: List, is_resume=True):
        """
        :param file_group:
        :param tasks: task 列表
        :param is_resume: 是否使用之前的log, true=resume, false=完整跑 tasks. 默认 True
        """
        self.file_group = file_group
        self.tasks = tasks
        # pipeline_log 上次pipeline的运行日志
        self.is_resume = is_resume
        if is_resume:
            self.pipeline_log: PipelineLog = self.file_group.load_pipeline_log()
        else:
            self.pipeline_log = None
        self.err_msg = None
        self.has_lock = False
        #
        print(self.description())

    def description(self):
        return f"""
=========== pipeline config ===========
flag_debug={self.flag_debug}
flag_split_image={self.flag_split_image}
=========== pipeline config ===========
        """

    def __eq__(self, other):
        if not isinstance(other, Pipeline):
            return False

        if self.file_group.meta.doc_id != other.file_group.meta.doc_id:
            return False
        if self.is_resume != other.is_resume:
            return False

        if len(self.tasks) != len(other.tasks):
            return False
        for idx in range(len(self.tasks)):
            task_1 = self.tasks[idx]
            task_2 = other.tasks[idx]
            if task_1 != task_2:
                return False
        return True

    def __call__(self, *args, **kwargs) -> Optional[str]:
        """ 进行流水线操作
        - 获取锁
        - 写日志分隔符
        - 处理每个 task
        - 释放锁 (finally)
        :return: err_msg
        """
        self._require_lock()
        #
        if self.has_lock:
            # status => in_progress
            self.file_group.meta.process_status = ProcessStatus.in_progress
            self.file_group.meta.updated_at = current_datetime()
            self.file_group.save_meta()

            # 写日志 delimiter
            next_task_idx, skip_page_num = find_next_task_and_skip_page(self.tasks, self.pipeline_log)
            if next_task_idx == 0 and len(skip_page_num) == 0:
                self.file_group.append_task_log_delimiter()  # 写日志分隔符

            # 逐个处理 task
            # 在 next_task_id前的 task全部跳过, 这些都成功执行
            # idx == next_task_idx 的task, 部分成功(记录在 skip_page_num中)
            # 其他 idx, 全量执行
            for idx, task_class in enumerate(self.tasks):
                if idx < next_task_idx:
                    logger.info(f'skip task {task_class.__name__}')
                    continue

                kwargs = {
                    'skip_page_num': skip_page_num if idx == next_task_idx else [],
                    'flag_split_image': self.flag_split_image,
                    'flag_debug': self.flag_debug
                }
                self.err_msg = self._process_one_task(idx, **kwargs)
                if self.err_msg:
                    break

            # 结束状态
            process_status = ProcessStatus.success if self.err_msg is None else ProcessStatus.fail
            self.file_group.meta.process_status = process_status
            if self.err_msg:
                self.file_group.meta.err_msg = self.err_msg
            self.file_group.meta.updated_at = current_datetime()
            self.file_group.save_meta()

            # 持久化
            self.file_group.persist()
        else:
            logger.warn(f'获锁失败: doc_id={self.file_group.meta.doc_id}')
        self._release_lock_if_necessary()
        return self.err_msg

    def _require_lock(self) -> None:
        if self.file_group.require_write_lock():
            self.has_lock = True
        else:
            self.err_msg = 'fail_require_lock'

    def _release_lock_if_necessary(self):
        if self.has_lock:
            self.file_group.release_write_lock()
            self.has_lock = False

    def _process_one_task(self, idx, **kwargs) -> Optional[str]:
        """
        处理单个 task
        :param idx:
        :return:
        """
        task_class = self.tasks[idx]
        task_name = task_class.__name__
        task_instance: PipelineTask = task_class(file_group=self.file_group, **kwargs)
        start_t = current_datetime()

        logger.info(f'start {task_name}  ..........')

        try:
            err_msg = task_instance()
        except Exception as ex:
            traceback.print_exc()
            err_msg = f'fail at task {task_name}, {ex}'
        self._record_log_task_type(start_t, task_instance, err_msg)  # 记录日志

        logger.info(f'end {task_name}  ..........')
        return err_msg

    def _record_log_task_type(self, start_t, task_instance, err_msg):
        """记录 task级别的 处理日志 """
        task_log_line = TaskLog(
            start_t=start_t,
            end_t=current_datetime(),
            task_name=type(task_instance).__name__,
            log_type=LogType.task_type,
            page_num=None,
            success=err_msg is None,
            err_msg=err_msg
        )
        self.file_group.append_task_log_line(task_log_line)
