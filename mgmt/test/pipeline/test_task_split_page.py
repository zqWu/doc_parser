import unittest

from file_group.file_group import FileGroup
from file_group.file_group_spec import FileGroupSpec
from file_store import local_file_store
from pipeline import TaskSplitPage
from test.test_utils import file_group_for_test


class TestTaskSplitPage(unittest.TestCase):
    """测试 切片 png / jpg / pdf """

    def test_image_png(self):
        file_group: FileGroup = file_group_for_test('../res/layout_2.png', local_file_store())
        task = TaskSplitPage(file_group)
        task()
        self.assertEqual(file_group.meta.total_pages_num, 1)
        doc_id = file_group.meta.doc_id
        self.assertTrue(file_group.file_store.has_file(doc_id, FileGroupSpec.get_page_image_rel_path(page_num=1)))
        self.assertFalse(file_group.file_store.has_file(doc_id, FileGroupSpec.get_page_image_rel_path(page_num=2)))

    def test_image_jpg(self):
        file_group: FileGroup = file_group_for_test('../res/page_0001.jpg', local_file_store())
        task = TaskSplitPage(file_group)
        task()
        self.assertEqual(file_group.meta.total_pages_num, 1)
        doc_id = file_group.meta.doc_id
        self.assertTrue(file_group.file_store.has_file(doc_id, FileGroupSpec.get_page_image_rel_path(page_num=1)))
        self.assertFalse(file_group.file_store.has_file(doc_id, FileGroupSpec.get_page_image_rel_path(page_num=2)))

    def test_pdf(self):
        file_group: FileGroup = file_group_for_test('../res/page_3.pdf', local_file_store())
        task = TaskSplitPage(file_group)
        task()

        doc_id = file_group.meta.doc_id
        self.assertTrue(file_group.file_store.has_file(doc_id, FileGroupSpec.get_page_image_rel_path(page_num=1)))
        self.assertTrue(file_group.file_store.has_file(doc_id, FileGroupSpec.get_page_image_rel_path(page_num=2)))
        self.assertTrue(file_group.file_store.has_file(doc_id, FileGroupSpec.get_page_image_rel_path(page_num=3)))
        self.assertFalse(file_group.file_store.has_file(doc_id, FileGroupSpec.get_page_image_rel_path(page_num=4)))
