import os
from unittest import TestCase

from file_store import memory_file_store
from file_store.abs_file_store import FileStore


class TestInMemoryFileStore(TestCase):
    def __test_file_store_save_check_read_rm(self, fs: FileStore):
        with open(__file__, 'rb') as file_object:
            file_bytes = file_object.read()

        rel_path = os.path.basename(__file__)
        doc_id = fs.generate_doc_id(rel_path)
        # save
        fs.save_file(doc_id, rel_path, file_bytes)
        # check
        self.assertTrue(fs.has_file(doc_id, rel_path))

        # read
        file_bytes2 = fs.load_file(doc_id, rel_path)
        self.assertEqual(file_bytes, file_bytes2)

        # rm
        fs.rm_file(doc_id, rel_path)
        has_file = fs.has_file(doc_id, rel_path)
        print(f'2 has_file={has_file}')
        self.assertFalse(fs.has_file(doc_id, rel_path))

    def test_in_memory_file_store(self):
        fs = memory_file_store()
        self.__test_file_store_save_check_read_rm(fs)

