import uuid
from typing import List, Optional

from common.utils import (
    current_date,
    current_time,
    try_parse_date,
    try_parse_time)
from file_group.data_model import FileGroupMeta
from file_group.file_group_spec import FileGroupSpec
from file_store.abs_file_store import FileStore
from file_store.file_system.abs_file_system import FileSystemAPI
from file_store.file_system.memory_file_system import MemoryFileSystem
from logger import get_logger

logger = get_logger(__name__)


class CommonFileStore(FileStore):
    """文件存储
        文件结构如下设计
            <file_store_root>/
                <doc_id_对应的_path>/
                    [这里存放 doc_id 对应的 FileGroup, 遵循 FileGroup规范]
                <doc_id_对应的_path>/
                    [这里存放 doc_id 对应的 FileGroup, 遵循 FileGroup规范]
        影响的方法:
                _doc_id_2_root_path: 知道 doc_id, 找到该 id 对应的 path
                list_doc_id: list 所有 doc_id.
                            与 _doc_id_2_root_path的具体实现相关
    """
    path_lock = 'lock'  # 锁设计, 文件 = <doc_id_root_dir>/lock

    def __init__(self, fsapi: FileSystemAPI):
        super().__init__()
        self.fsapi = fsapi

    def description(self) -> str:
        return f'{self.__class__.__name__}, fsapi={self.fsapi.__class__.__name__}'

    def generate_doc_id(self, source_doc_name: str) -> str:
        """doc_id格式 yyyy_mm_dd_{uuid}"""
        uuid_str = str(uuid.uuid4()).replace('-', '_')
        return f'{current_date()}_{current_time()}_{uuid_str}'

    def _doc_id_2_path(self, doc_id: str) -> str:
        yyyy_mm_dd, uuid_str = doc_id[:10], doc_id[11:]
        return f'{yyyy_mm_dd}/{uuid_str}'

    def url_of(self, doc_id, rel_path):
        doc_root_rel_path = self.fsapi.join_two_path(self._doc_id_2_path(doc_id), rel_path)
        return self.fsapi.fsapi_url_of(doc_root_rel_path)

    def list_doc_id(self) -> List[dict]:
        """查询所有的doc_id
        合法的目录结构是 <file_store_root>/yyyy_mm_dd/HH_MM_SS_<uuid>
        """
        doc_id_list = []
        for a_dir in self.fsapi.fsapi_list_root_dir():
            if not self.fsapi.fsapi_isdir(a_dir):
                continue

            # a_dir 必须是 yyyy_mm_dd 这个格式
            if not try_parse_date(a_dir):
                continue

            # 在 <file_store_root>/a_dir/ 下继续寻找
            for a_sub_dir in self.fsapi.fsapi_listdir(a_dir):
                rel_path = self.fsapi.join_two_path(a_dir, a_sub_dir)
                if not self.fsapi.fsapi_isdir(rel_path):
                    continue
                if len(a_sub_dir) < 10:  # HH_MM_SS_xxx
                    continue

                a_time = a_sub_dir[:8]
                if not try_parse_time(a_time):
                    continue

                meta_file = self.fsapi.join_two_path(rel_path, FileGroupSpec.path_meta)
                if not self.fsapi.fsapi_isfile(meta_file):
                    continue
                # try read meta_file, and get doc_id
                file_bytes = self.fsapi.fsapi_readfile(meta_file)
                file_str = file_bytes.decode(encoding='utf8')
                try:
                    meta = FileGroupMeta.deserialize_from_str_or_dict(file_str)
                    if meta.doc_id:
                        doc_id_list.append({'doc_id': meta.doc_id, 'ext_id': meta.ext_id})
                except Exception as ex:
                    logger.error(f'无法解析 meta.json, path={meta_file},str={file_str}', ex)

        return doc_id_list

    def _get_file_rel_path(self, doc_id: str, rel_path: Optional[str]) -> str:
        """
        根据 doc_id, rel_path, 得到路径
        :param doc_id:
        :param rel_path:
        :return:
        """
        doc_root_rel_path = self._doc_id_2_path(doc_id)
        return self.fsapi.join_two_path(doc_root_rel_path, rel_path)

    def has_file(self, doc_id: str, rel_path: str):
        file_path: str = self._get_file_rel_path(doc_id, rel_path)
        return self.fsapi.fsapi_exists(file_path)

    def has_dir(self, doc_id, rel_path: str):
        file_path: str = self._get_file_rel_path(doc_id, rel_path)
        return self.fsapi.fsapi_exists_dir(file_path)

    def save_file(self, doc_id: str, rel_path: str, file_bytes, encoding=None) -> str:
        """保存文件, 得到文件 url (本地地址 或 远程地址)"""
        file_path: str = self._get_file_rel_path(doc_id, rel_path)

        dir_path = self.fsapi.fsapi_dirname(file_path)
        self.fsapi.fsapi_mkdirs(dir_path)
        return self.fsapi.fsapi_writefile(file_path, file_bytes)

    def rm_file(self, doc_id: str, rel_path: str):
        file_path = self._get_file_rel_path(doc_id, rel_path)
        if self.fsapi.fsapi_exists(file_path):
            # 删除文件夹
            if self.fsapi.fsapi_isdir(file_path):
                self.fsapi.fsapi_removetree(file_path)
            # 删除文件
            elif self.fsapi.fsapi_isfile(file_path):
                self.fsapi.fsapi_remove(file_path)

    def load_file(self, doc_id: str, rel_path: str):
        file_path = self._get_file_rel_path(doc_id, rel_path)
        if self.fsapi.fsapi_exists(file_path):
            return self.fsapi.fsapi_readfile(file_path)
        else:
            return None

    def list_direct_dir(self, doc_id: str, rel_path: str):
        file_path = self._get_file_rel_path(doc_id, rel_path)
        result = []
        if self.fsapi.fsapi_exists_dir(file_path):
            files_and_dirs = self.fsapi.fsapi_listdir(file_path)
            for a_dir in files_and_dirs:
                a_dir_rel = self.fsapi.join_two_path(rel_path, a_dir)
                if self.fsapi.fsapi_isdir(self._get_file_rel_path(doc_id, a_dir_rel)):
                    result.append(a_dir)
        return result

    def require_write_lock(self, doc_id: str) -> bool:
        if isinstance(self.fsapi, MemoryFileSystem):
            # 对内存存储, 没有争用情况, 所以无需锁存在
            return True
        file_path = self._get_file_rel_path(doc_id, self.path_lock)
        if self.fsapi.fsapi_exists(file_path):
            return False
        # 创建一个空文件 lock
        dir_path = self.fsapi.fsapi_dirname(file_path)
        self.fsapi.fsapi_mkdirs(dir_path)
        self.fsapi.fsapi_writefile(file_path, None)
        return True

    def release_write_lock(self, doc_id: str):
        if isinstance(self.fsapi, MemoryFileSystem):
            # 对内存存储, 无需锁存在, 也不需要释放
            pass
        file_path = self._get_file_rel_path(doc_id, self.path_lock)
        if self.fsapi.fsapi_exists(file_path):
            self.fsapi.fsapi_remove(file_path)

    def append_byte(self, doc_id, rel_path, file_bytes):
        file_path = self._get_file_rel_path(doc_id, rel_path)
        self.fsapi.fsapi_append(file_path, file_bytes)

    def delete_doc(self, doc_id):
        doc_root_rel_path = self._doc_id_2_path(doc_id)
        self.fsapi.fsapi_removetree(doc_root_rel_path)

    def persist(self, doc_id):
        self.fsapi.fsapi_persist(doc_id)
