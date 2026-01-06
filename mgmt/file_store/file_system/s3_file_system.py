import os

from common.utils import join_two_path
from ext_api.s3.s3_api import S3API
from file_store.file_system.abs_file_system import FileSystemAPI

s3_api = S3API()


class S3FileSystem(FileSystemAPI):
    """minio, 对象存储"""

    def __init__(self, fs_root_dir: str = 'output'):
        super().__init__()
        self.fs_root_dir = fs_root_dir

    def fsapi_root_path(self):
        return self.fs_root_dir

    def fsapi_url_of(self, doc_root_rel_path):
        object_key = join_two_path(self.fs_root_dir, doc_root_rel_path)
        if not object_key.startswith('/'):
            object_key = '/' + object_key
        return s3_api.return_url_prefix + object_key

    def join_two_path(self, rel_path1, rel_path2):
        return join_two_path(rel_path1, rel_path2)

    def fsapi_exists(self, rel_path):
        key = join_two_path(self.fsapi_root_path(), rel_path)
        return s3_api.file_exists(object_key=key)

    def fsapi_exists_dir(self, rel_path):
        return s3_api.dir_exists(rel_path)

    def fsapi_isdir(self, rel_path):
        if self.fsapi_isfile(rel_path):
            return False
        return True

    def fsapi_isfile(self, rel_path):
        key = join_two_path(self.fsapi_root_path(), rel_path)
        return s3_api.file_exists(key)

    def fsapi_mkdirs(self, rel_path):
        pass

    def fsapi_listdir(self, rel_path):
        key = join_two_path(self.fsapi_root_path(), rel_path)
        return s3_api.list_dir(key)

    def fsapi_list_root_dir(self):
        return s3_api.list_dir(self.fs_root_dir)

    def fsapi_dirname(self, rel_path):
        key = join_two_path(self.fsapi_root_path(), rel_path)
        return os.path.dirname(key)

    def fsapi_remove(self, rel_path):
        key = join_two_path(self.fsapi_root_path(), rel_path)
        return s3_api.delete(key)

    def fsapi_removetree(self, rel_path):
        key = join_two_path(self.fsapi_root_path(), rel_path)
        return s3_api.delete_prefix(key)

    def fsapi_readfile(self, rel_path):
        key = join_two_path(self.fsapi_root_path(), rel_path)
        return s3_api.read_file(key)

    def fsapi_writefile(self, rel_path, file_bytes):
        key = join_two_path(self.fsapi_root_path(), rel_path)
        access_url = s3_api.save_file(key, file_bytes)
        return access_url

    def fsapi_append(self, rel_path, file_bytes):
        key = join_two_path(self.fsapi_root_path(), rel_path)
        s3_api.append_bytes(key, file_bytes)

    def fsapi_persist(self, doc_id):
        pass
