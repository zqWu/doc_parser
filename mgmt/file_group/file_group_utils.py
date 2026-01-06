from typing import Optional

from common.utils import current_datetime
from file_group.data_model import (
    ProcessStatus,
    FileGroupMeta
)
from file_group.file_group import FileGroup
from file_group.file_group_spec import FileGroupSpec
from file_store.abs_file_store import FileStore
from logger import get_logger

logger = get_logger(__name__)


def load_from_fs(doc_id: str, file_store: FileStore) -> Optional[FileGroup]:
    """
    从现有状态中进行恢复
    - 读取 meta.json
    - 读取 pages
    :param doc_id:
    :param file_store:
    :return:
    """
    # meta.json
    meta = _load_meta_from_fs(doc_id, file_store)
    if meta is None:
        return None

    file_group: FileGroup = FileGroup(meta=meta, file_store=file_store)
    return file_group


def _load_meta_from_fs(doc_id: str, file_store: FileStore) -> Optional[FileGroupMeta]:
    the_str = file_store.load_file_str(doc_id, FileGroupSpec.path_meta)
    if the_str is not None:
        try:
            return FileGroupMeta.deserialize_from_str_or_dict(the_str)
        except Exception as ex:
            logger.error(f'cannot load meta of doc_id={doc_id}', ex)
    return None


def init_on_new_doc(source_doc_name: str, file_bytes, file_store: FileStore, ext_id: str = None) -> FileGroup:
    """根据文件创建一个 file_group
    :param source_doc_name: 源文档名
    :param file_bytes: 源文档内容 bytes
    :param file_store: file_store
    :param ext_id: 外部id
    :return:
    """
    doc_id = file_store.generate_doc_id(source_doc_name)

    # 源文档保存
    file_store.save_file(doc_id, source_doc_name, file_bytes)

    # 创建 file group
    curr_time = current_datetime()
    fg_meta = FileGroupMeta(
        doc_id=doc_id,
        source_doc_name=source_doc_name,
        process_status=ProcessStatus.wait,
        created_at=curr_time,
        updated_at=curr_time,
        total_pages_num=-1,
        ext_id=ext_id,
    )

    file_group = FileGroup(meta=fg_meta, file_store=file_store)
    file_group.save_meta()  # 保存 file_group

    return file_group
