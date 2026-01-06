import os
import shutil
from pathlib import Path

from common.utils import join_two_path
from file_store.file_system.abs_file_system import FileSystemAPI


class LocalFileSystem(FileSystemAPI):
    """本地文件系统"""

    def __init__(self, fs_root_dir: str = 'output'):
        super().__init__()
        this_dir = os.path.dirname(__file__)
        self.fs_root_dir = join_two_path(this_dir, fs_root_dir)

    def fsapi_root_path(self):
        return self.fs_root_dir

    def fsapi_url_of(self, doc_root_rel_path):
        return join_two_path(self.fs_root_dir, doc_root_rel_path)

    def join_two_path(self, rel_path1, rel_path2):
        return join_two_path(rel_path1, rel_path2)

    def fsapi_exists(self, rel_path):
        return os.path.exists(self._abs_path(rel_path))

    def fsapi_exists_dir(self, rel_path):
        return self.fsapi_exists(rel_path)

    def fsapi_isdir(self, rel_path):
        return os.path.isdir(self._abs_path(rel_path))

    def fsapi_isfile(self, rel_path):
        return os.path.isfile(self._abs_path(rel_path))

    def fsapi_mkdirs(self, rel_path):
        folder = Path(self._abs_path(rel_path))
        folder.mkdir(parents=True, exist_ok=True)

    def fsapi_listdir(self, rel_path):
        return os.listdir(self._abs_path(rel_path))

    def fsapi_list_root_dir(self):
        return os.listdir(self.fs_root_dir)

    def fsapi_dirname(self, rel_path):
        return os.path.dirname(self._abs_path(rel_path))

    def fsapi_remove(self, rel_path):
        os.remove(self._abs_path(rel_path))

    def fsapi_removetree(self, rel_path):
        shutil.rmtree(self._abs_path(rel_path))

    def fsapi_readfile(self, rel_path):
        abs_path = self._abs_path(rel_path)
        with open(abs_path, mode='rb') as f:
            return f.read()

    def fsapi_writefile(self, rel_path, file_bytes):
        abs_path = self._abs_path(rel_path)
        with open(abs_path, mode='wb') as f:
            if file_bytes is not None:
                f.write(file_bytes)
        return abs_path

    def fsapi_append(self, rel_path, file_bytes):
        abs_path = self._abs_path(rel_path)
        with open(abs_path, mode='ab') as f:
            f.write(file_bytes)

    def fsapi_persist(self, doc_id):
        pass

    def _abs_path(self, rel_path: str) -> str:
        """ 得到绝对路径, 在 本地文件系统中, 需要绝对路径 """
        return join_two_path(self.fsapi_root_path(), rel_path)
