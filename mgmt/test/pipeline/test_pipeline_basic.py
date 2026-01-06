import unittest

from file_group.file_group import FileGroup
from file_store import local_file_store, memory_file_store, s3_file_store
from pipeline import basic_parse_pipeline
from test.test_utils import file_group_for_test


class TestPipeline(unittest.TestCase):

    def test_default_pipeline(self):
        """简单测试 + local store"""
        file_group: FileGroup = file_group_for_test('../res/page.png', local_file_store())
        pipeline = basic_parse_pipeline(file_group)
        err_msg = pipeline()
        self.assertTrue(err_msg is None)

    def test_default_pipeline_memory(self):
        """使用 内存 存储"""
        file_group: FileGroup = file_group_for_test('../res/page.png', memory_file_store())
        pipeline = basic_parse_pipeline(file_group)
        err_msg = pipeline()
        self.assertTrue(err_msg is None)

    def test_default_pipeline_s3(self):
        """使用 minio 存储"""
        file_group: FileGroup = file_group_for_test('../res/page.png', s3_file_store())
        pipeline = basic_parse_pipeline(file_group)
        err_msg = pipeline()
        self.assertTrue(err_msg is None)
