from typing import List, Optional

from file_store import FileStore


class DocIdMgmt:
    """记录/查询 全部的 doc_id"""
    _doc_id_list = []  # doc_id, ext_id

    @staticmethod
    def list_doc_id() -> List[dict]:
        return DocIdMgmt._doc_id_list.copy()

    @staticmethod
    def register(doc_id, ext_id=None):
        DocIdMgmt._doc_id_list.append({'doc_id': doc_id, 'ext_id': ext_id})

    @staticmethod
    def boost(file_store: FileStore):
        DocIdMgmt._doc_id_list = file_store.list_doc_id()

    @staticmethod
    def get_doc_id_by_ext_id(ext_id: str) -> Optional[str]:
        if ext_id:
            for e in DocIdMgmt._doc_id_list:
                if ext_id == e['ext_id']:
                    return e['doc_id']

    @staticmethod
    def unregister(doc_id):
        target = None
        for entry in DocIdMgmt._doc_id_list:
            if entry['doc_id'] == doc_id:
                target = entry
                break
        if target:
            DocIdMgmt._doc_id_list.remove(target)
