from typing import List, Optional


class FileStore:
    """
    文件存储
    FileStore是支撑 FileGroup的lib
    基本只允许从 FileGroup / file_group_utils 中对 FileStore的方法调用
    """

    def description(self):
        raise 'TODO'

    def list_doc_id(self) -> List[dict]:
        """
        查询所有的doc_id
        这个方法允许 被 FileGroup外的 调用
        """
        raise 'TODO'

    def generate_doc_id(self, source_doc_name: str) -> str:
        """生成 doc_id, 要求全局唯一"""
        raise 'TODO'

    def url_of(self, doc_id, rel_path):
        """获取文件 url"""
        raise 'TODO'

    def has_file(self, doc_id: str, rel_path: str):
        """
        判断文件是否存在
        :param doc_id:
        :param rel_path: 相对路径
        :return:
        """
        raise 'TODO'

    def has_dir(self, doc_id, rel_path: str):
        raise 'TODO'

    def save_file(self, doc_id: str, rel_path: str, file_bytes, encoding: Optional[str] = None) -> str:
        """在 doc_id 这个存储路径下, 进行存储
        :param encoding:
        :param doc_id: doc_id 由 file_store生成的, 需要根据这个得到 该 doc_id的存储根路径
        :param rel_path: 如 page/page_1/page_info.json
        :param file_bytes: 文件内容 bytes
        :param encoding: 文本保存时需要
        :return: 本地地址 or 远程访问地址
        """
        raise 'TODO'

    def rm_file(self, doc_id: str, rel_path: str):
        """
        删除文件(单个)
        删除文件夹(以及文件夹下所有内容)
        :param doc_id:
        :param rel_path:
        :return:
        """
        raise 'TODO'

    def load_file(self, doc_id: str, rel_path: str):
        """根据 doc_id 得到 bytes"""
        raise 'TODO'

    def list_direct_dir(self, doc_id: str, rel_path: str) -> List[str]:
        """
        list 某个文件夹下的 【直接子文件夹】, 不递归
        :param doc_id:
        :param rel_path:
        :return:
        """
        raise 'TODO'

    def require_write_lock(self, doc_id: str) -> bool:
        """获取写锁, 防止多线程/进程 都修改, 如果 false 则表示正在有写进程"""
        raise 'TODO'

    def release_write_lock(self, doc_id: str):
        """释放锁"""
        raise 'TODO'

    def append_byte(self, doc_id, rel_path, file_bytes):
        raise 'TODO'

    def delete_doc(self, doc_id):
        raise 'TODO'

    def persist(self, doc_id):
        """
        进行持久化, 有些 file_store 需要这个 在buffer和性能方面进行提升
        如果 file_store使用了 cache, 则需要进行 persist
        """
        raise 'TODO'

    def save_file_str(self, doc_id: str, rel_path: str, content: str):
        """保存文件, 文件内容 = str. 不要覆盖这个方法 """
        file_bytes = content.encode()
        return self.save_file(doc_id, rel_path, file_bytes, encoding='utf8')

    def load_file_str(self, doc_id: str, rel_path: str) -> Optional[str]:
        """读取文件, 返回 str. 不要覆盖这个方法"""
        file_bytes = self.load_file(doc_id, rel_path)
        if file_bytes is None:
            return None
        return file_bytes.decode('utf8')

    def append_str(self, doc_id, rel_path, content):
        """追加文本. 不要覆盖这个方法"""
        file_bytes = content.encode('utf8')
        return self.append_byte(doc_id, rel_path, file_bytes)
