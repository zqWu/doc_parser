from typing import Optional

from file_group.data_model import TaskLog, dataclass_to_str, LogType, PipelineLog
from file_group.file_group_spec import FileGroupSpec
from logger import get_logger

logger = get_logger(__name__)

log_leading_new_line = '\n'


class FileGroupLog:
    def __init__(self, fg: 'FileGroup'):
        self.fg = fg
        self.meta = fg.meta
        self.file_store = fg.file_store
        #
        self.log_buffer = []
        self.max_buffered_log_size = 100  # 设置=0就没有buffer功能

    def append_task_log_delimiter(self) -> None:
        """ 在日志文件中, append一个 begin 分隔符 """
        self.file_store.append_str(self.meta.doc_id,
                                   FileGroupSpec.path_task_log,
                                   log_leading_new_line + FileGroupSpec.task_log_delimiter)

    def append_task_log_line(self, log_line: TaskLog) -> None:
        """在日志文件中, append 日志行"""
        one_log_str = '\n' + dataclass_to_str(log_line)
        self.log_buffer.append(one_log_str)
        self._flush_log_buffer(force=log_line.log_type == LogType.task_type)  # task_type时强制flush

    def _flush_log_buffer(self, force: bool) -> None:
        if (not force) and len(self.log_buffer) < self.max_buffered_log_size:
            return
        logger.debug(f'flush log_buffer, write_count={len(self.log_buffer)}')
        self.file_store.append_str(self.meta.doc_id, FileGroupSpec.path_task_log, ''.join(self.log_buffer))
        self.log_buffer = []

    def load_pipeline_log(self) -> Optional[PipelineLog]:
        # task.log
        file_store = self.file_store
        doc_id = self.meta.doc_id
        pipeline_log = None

        if file_store.has_file(doc_id, FileGroupSpec.path_task_log):
            the_str = file_store.load_file_str(doc_id, FileGroupSpec.path_task_log)

            # 逐行读取
            delimiter = None
            task_logs = []
            for line in reversed(the_str.splitlines()):
                if line == FileGroupSpec.task_log_delimiter:
                    delimiter = line
                    break
                elif line == '':
                    continue
                else:
                    try:
                        task_logs.append(TaskLog.deserialize_from_str_or_dict(line))
                    except Exception as ex:
                        logger.error(f'日志解析出错, {line}', ex)
                        break
            pipeline_log = PipelineLog(delimiter, task_logs[::-1])
        return pipeline_log
