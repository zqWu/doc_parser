import unittest

from file_group.file_group import FileGroup
from file_store import memory_file_store
from pipeline import Pipeline, TaskSplitPage
from test.pipeline.task_fallible1 import TaskFallible1
from test.pipeline.task_fallible2 import TaskFallible2
from test.test_utils import file_group_for_test


def test_unreliable_pipeline(file_group: FileGroup) -> Pipeline:
    """不可靠的流水线, 模拟经常出错"""
    return Pipeline(file_group=file_group, tasks=[
        TaskSplitPage,
        TaskFallible1,
        TaskFallible2,
        TaskFallible1,
        TaskFallible1,
    ])


class TestPipeline(unittest.TestCase):

    def test_unreliable_pipeline(self):
        """模拟过程出错处理"""
        file_group: FileGroup = file_group_for_test('../res/page_3.pdf', memory_file_store())
        pipeline = test_unreliable_pipeline(file_group)
        err_msg = pipeline()
        retry_count = 1000
        while err_msg is not None:
            retry_count -= 1
            if retry_count == 0:
                break
            pipeline = test_unreliable_pipeline(file_group)
            err_msg = pipeline()

        self.assertTrue(err_msg is None)
