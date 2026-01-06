from typing import Optional

from common.utils import current_datetime
from file_group.data_model import LogType, TaskLog
from file_group.file_group import FileGroup
from logger import get_logger

logger = get_logger(__name__)


class PipelineTask:
    """
    pipeline 中的某个任务
    task是分 stage的
    task_parse: 文档/图片解析
    task_knowledge_engineer: 知识工程, 对解析的文档做处理,
    task_chunk: 切片, 存入向量库
    """

    def __init__(self, file_group: FileGroup, **kwargs):
        """
        一些典型的 kwargs

        flag_debug: 通用标志物. debug用

        skip_page_num: 在逐页处理时, 跳过哪些页. 在出错重试时用到. 默认=[]
        self.skip_page_num = kwargs['skip_page_num'] if 'skip_page_num' in kwargs else []

        flag_split_image: 在处理时, 是否把bbox的图片切片并保存
        """
        self.file_group = file_group
        self.flag_debug = kwargs['flag_debug'] if 'flag_debug' in kwargs else False

    def __call__(self, *args, **kwargs) -> Optional[str]:
        """
        :param args:
        :param kwargs:
        :return: str=err_msg
        """
        raise 'TODO'

    def prerequisite_check(self, *args, **kwargs) -> Optional[str]:
        """调节检测: task有些有依赖, A依赖于B的结果. 这个方法就是在运行 task前检测状
        :return str=err_msg
        """
        return None

    def record_log_page_type(self, start_t, page_num, err_msg: str = None):
        """记录 page级别的 处理日志 """
        task_log_line = TaskLog(
            start_t=start_t,
            end_t=current_datetime(),
            task_name=type(self).__name__,
            log_type=LogType.page_type,
            page_num=page_num,
            success=err_msg is None,
            err_msg=err_msg
        )
        self.file_group.append_task_log_line(task_log_line)
