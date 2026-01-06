import pathlib

import fs
import fs.copy

from common.utils import join_two_path
from file_store.file_system import FileSystemAPI


class MemoryFileSystem(FileSystemAPI):
    """内存文件系统"""

    def __init__(self, persist_dir='output'):
        super().__init__()
        self.persist_dir = persist_dir
        self.fs_root_dir = '/'
        self.mem_fs = fs.open_fs('mem://')

    def fsapi_root_path(self):
        return self.fs_root_dir

    def fsapi_url_of(self, doc_root_rel_path):
        return join_two_path(self.fs_root_dir, doc_root_rel_path)

    def join_two_path(self, path1, path2):
        return join_two_path(path1, path2)

    def fsapi_exists(self, rel_path):
        return self.mem_fs.exists(rel_path)

    def fsapi_exists_dir(self, rel_path):
        return self.fsapi_exists(rel_path)

    def fsapi_isdir(self, rel_path):
        return self.mem_fs.isdir(rel_path)

    def fsapi_isfile(self, rel_path):
        return self.mem_fs.isfile(rel_path)

    def fsapi_mkdirs(self, rel_path):
        self.mem_fs.makedirs(rel_path, recreate=True)  # recreate =True to ignore existing directories

    def fsapi_listdir(self, rel_path):
        return self.mem_fs.listdir(rel_path)

    def fsapi_list_root_dir(self):
        return self.mem_fs.listdir(self.fs_root_dir)

    def fsapi_dirname(self, rel_path):
        return str(pathlib.Path(rel_path).parent)
        # return self.mem_fs.dirname(rel_path)
        # 'MemoryFS' object has no attribute 'dirname'

    def fsapi_remove(self, rel_path):
        self.mem_fs.remove(rel_path)

    def fsapi_removetree(self, rel_path):
        self.mem_fs.rmtree(rel_path)

    def fsapi_readfile(self, rel_path):
        with self.mem_fs.open(rel_path, mode='rb') as f:
            return f.read()

    def fsapi_writefile(self, rel_path, file_bytes):
        with self.mem_fs.open(rel_path, mode='wb') as f:
            if file_bytes is not None:
                f.write(file_bytes)
        return rel_path

    def fsapi_append(self, rel_path, file_bytes):
        with self.mem_fs.open(rel_path, mode='ab') as f:
            f.write(file_bytes)

    def fsapi_persist(self, doc_id):
        """把 内存文件系统进行持久化
        :param doc_id:
        """
        mem_fs = self.mem_fs
        with fs.open_fs(self.persist_dir) as os_fs:
            fs.copy.copy_fs(mem_fs, os_fs)
