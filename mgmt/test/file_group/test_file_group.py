import unittest

from file_group.file_group import FileGroup
from file_group.file_group_utils import load_from_fs
from file_store import local_file_store, memory_file_store, s3_file_store
from file_store.abs_file_store import FileStore
from test.test_utils import file_group_for_test


class TestSplitPageTask(unittest.TestCase):

    def test_init_on_new_doc(self):
        file_group: FileGroup = file_group_for_test('../res/layout_2.png', local_file_store())
        #
        doc_id = file_group.meta.doc_id
        file_store: FileStore = file_group.file_store

        doc_url = file_group.get_doc_url()
        print(doc_url)
        # load
        file_group2 = load_from_fs(doc_id, file_store)
        self.assertEqual(file_group.meta, file_group2.meta)

    def test_init_on_new_doc2(self):
        file_group: FileGroup = file_group_for_test('../res/page_3.pdf', s3_file_store())
        #
        doc_id = file_group.meta.doc_id
        file_store: FileStore = file_group.file_store

        doc_url = file_group.get_doc_url()
        print(doc_url)

        # load
        file_group2 = load_from_fs(doc_id, file_store)
        self.assertEqual(file_group.meta, file_group2.meta)

    def test_init_on_new_doc3(self):
        file_group: FileGroup = file_group_for_test('../res/page_3.pdf', memory_file_store())
        #
        doc_id = file_group.meta.doc_id
        file_store: FileStore = file_group.file_store

        doc_url = file_group.get_doc_url()
        print(doc_url)
        # load
        file_group2 = load_from_fs(doc_id, file_store)
        self.assertEqual(file_group.meta, file_group2.meta)
        file_group2.persist()
