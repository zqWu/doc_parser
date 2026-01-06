from file_group.file_group import FileGroup
from test.pipeline.task_fallible1 import TaskFallible1


class TaskFallible2(TaskFallible1):
    """ 随机出错 task """

    def __init__(self, file_group: FileGroup, **kwargs):
        super().__init__(file_group, **kwargs)

