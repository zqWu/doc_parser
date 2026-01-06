import json
import os
from enum import Enum
from typing import List, Union, Optional

from dotenv import load_dotenv

from common.utils import current_datetime
from ext_api.s3.s3_api import S3API
from file_group.data_model import ProcessStatus, PageInfo, TableContent, MergeCell
from file_group.file_group import FileGroup
from file_group.file_group_utils import init_on_new_doc, load_from_fs
from file_store import FileStore, s3_file_store, local_file_store
from logger import get_logger
from pipeline import Pipeline, basic_parse_pipeline, parse_confirmed_pipeline
from pipeline.data_model import BboxLabel
from pipeline.task_translate.extract_chunk import Chunk
from service import DocIdMgmt, default_queue

logger = get_logger(__name__)
load_dotenv()
flag_debug = os.getenv('flag_debug') == '1'  # True | False

# file store init
s3_store: FileStore = s3_file_store()
local_store: FileStore = local_file_store()
_the_file_store = local_store if flag_debug else s3_store
DocIdMgmt.boost(_the_file_store)  # 启动时需要初始化

s3API = S3API()

# queue init
queue_producer = default_queue()

logger.info('========= service config =========')
logger.info(f'flag_debug={flag_debug}')
logger.info(f'file_store={_the_file_store.description()}')
logger.info('========= service config =========')


class ReturnCode(int, Enum):
    ok: int = 0  # 一切ok
    doc_fail: int = 1  # 文档状态=失败
    doc_in_progress: int = 2  # 文档状态=处理中
    not_such_doc_id: int = 3  # 不存在的 doc_id
    doc_not_success: int = 4  # 文档状态 非成功(失败/处理中)
    doc_md_not_ready: int = 5  # md未生成
    queue_add_error: int = 6  # 进入队列错误(队列已满?)


def create_doc_and_parse(
        file_name: str,
        file_bytes,
        file_store: FileStore = _the_file_store,
        ext_id: str = None
):
    file_group = init_on_new_doc(
        source_doc_name=file_name,
        file_bytes=file_bytes,
        file_store=file_store,
        ext_id=ext_id,
    )
    # 记录 doc_id
    doc_id = file_group.meta.doc_id
    DocIdMgmt.register(doc_id=doc_id, ext_id=ext_id)
    # 创建一个pipeline, 放进处理队列
    pipeline: Pipeline = basic_parse_pipeline(file_group)
    err_msg = queue_producer.put(pipeline)
    #
    if err_msg:
        return {
            'code': ReturnCode.queue_add_error,
            'err_msg': err_msg
        }
    return {
        'code': ReturnCode.ok,
        'doc_name': file_name,
        'doc_id': doc_id,
    }


def get_parse_info(doc_id: str, file_store: FileStore = _the_file_store):
    fg = load_from_fs(doc_id, file_store)
    if fg is None:
        return {'code': ReturnCode.not_such_doc_id, 'err_msg': f'不存在 doc_id = {doc_id} '}

    status = fg.meta.process_status
    # wait in_progress fail
    if status == ProcessStatus.fail:
        return {'code': ReturnCode.doc_fail, 'err_msg': f'文档状态 = {status}, msg={fg.meta.err_msg}'}
    if status != ProcessStatus.success:
        return {'code': ReturnCode.doc_in_progress, 'err_msg': f'文档状态 = {status}, msg={fg.meta.err_msg}'}
    # success
    file_group: FileGroup = load_from_fs(doc_id, file_store)
    return {
        'code': ReturnCode.ok,
        'data': {
            'doc_id': file_group.meta.doc_id,
            'doc_name': file_group.meta.source_doc_name,
            'doc_url': file_group.get_doc_url(),
            'total_pages_num': file_group.meta.total_pages_num,
            'pages': file_group.get_all_pages(),
        }
    }


def delete_doc(doc_id: str, file_store: FileStore = _the_file_store):
    file_store.delete_doc(doc_id)
    DocIdMgmt.unregister(doc_id)
    return {'code': ReturnCode.ok}


def update_page_info(save_list: Union[PageInfo, List[PageInfo]], file_store: FileStore = _the_file_store):
    if isinstance(save_list, PageInfo):
        save_list = [save_list]
    page_info_0 = save_list[0]

    file_group: FileGroup = load_from_fs(page_info_0.doc_id, file_store)
    if file_group is None:
        return f'doc_id = {page_info_0.doc_id} not exists'

    curr_dt = current_datetime()
    page_list = []
    for page_info in save_list:
        if page_info.elements:
            for ele in page_info.elements:
                if ele.label == BboxLabel.Table:
                    _process_table_content(ele.content)
        page_info.updated_at = curr_dt
        page_list.append(page_info)
    file_group.save_page_info(page_list)
    return {'code': ReturnCode.ok}


def _process_table_content(content: TableContent):
    rows: List[List[Optional[str]]] = content.data
    merge_cells: List[MergeCell] = content.mergeCells
    # col row rowspan colspan
    for mc in merge_cells:
        cell_content: str = rows[mc.row][mc.col]
        for row_idx in range(mc.row, mc.row + mc.rowspan):
            for col_idx in range(mc.col, mc.col + mc.colspan):
                rows[row_idx][col_idx] = cell_content

    # 确认 rows 没有 null
    for a_row in rows:
        for idx in range(len(a_row)):
            if a_row[idx] is None:
                a_row[idx] = ''  # 有些没有值的cell, 使用''代替


def retry_when_fail(doc_id: str, file_store: FileStore = _the_file_store):
    if queue_producer.is_in_progress(doc_id):
        return {'code': ReturnCode.doc_in_progress, 'err_msg': f'该doc_id 正在被处理'}

    file_group: FileGroup = load_from_fs(doc_id, file_store)
    if file_group is None:
        return {'code': ReturnCode.not_such_doc_id, 'err_msg': f'doc_id = {doc_id} not exists'}

    file_group.release_write_lock()  # 强制释放锁
    # 放进处理队列
    pipeline: Pipeline = basic_parse_pipeline(file_group)
    err_msg = queue_producer.put(pipeline)
    if err_msg:
        return {'code': ReturnCode.queue_add_error, 'err_msg': err_msg}
    return {'code': ReturnCode.ok}


def doc_parse_confirm(doc_id: str, file_store: FileStore = _the_file_store):
    file_group: FileGroup = load_from_fs(doc_id, file_store)
    if file_group is None:
        return f'doc_id = {doc_id} not exists'

    # 放进处理队列
    file_group.meta.md_ready_at = None
    file_group.save_meta()
    #
    pipeline: Pipeline = parse_confirmed_pipeline(file_group)
    err_msg = queue_producer.put(pipeline)
    if err_msg:
        return {'code': ReturnCode.queue_add_error, 'err_msg': err_msg}
    return {'code': ReturnCode.ok}


def get_doc_md(doc_id: str, file_store: FileStore = _the_file_store):
    fg = load_from_fs(doc_id, file_store)
    if fg is None:
        return {'code': ReturnCode.not_such_doc_id, 'err_msg': f'不存在 doc_id = {doc_id} '}

    status = fg.meta.process_status
    # wait in_progress fail
    if status != ProcessStatus.success:
        return {'code': ReturnCode.doc_not_success, 'err_msg': f'文档状态 = {status}, msg={fg.meta.err_msg}'}
    if not fg.meta.md_ready_at:
        return {'code': ReturnCode.doc_md_not_ready, 'err_msg': f'未生成, 请触发其生成(或已在队列中等待生成)'}
    # success
    return {
        'code': ReturnCode.ok,
        'data': fg.get_doc_markdown()
    }


def get_doc_chunk(doc_id: str, file_store: FileStore = _the_file_store):
    fg: FileGroup = load_from_fs(doc_id, file_store)
    if fg is None:
        return f'doc_id = {doc_id} not exists'

    status = fg.meta.process_status
    if status != ProcessStatus.success:
        return {'code': ReturnCode.doc_not_success, 'err_msg': f'文档状态 = {status}, msg={fg.meta.err_msg}'}
    if not fg.meta.md_ready_at:
        return {'code': ReturnCode.doc_md_not_ready, 'err_msg': f'未生成, 请触发其生成(或已在队列中等待生成)'}

    chunk_list_str = fg.get_chunks()
    chunk_list: List[Chunk] = json.loads(chunk_list_str)
    return {
        'code': ReturnCode.ok,
        'data': chunk_list
    }


def create_from_s3(object_key: str, file_name: str, ext_id: str):
    logger.debug(f'create_from_s3, object_key={object_key}')
    doc_id = DocIdMgmt.get_doc_id_by_ext_id(ext_id)
    if doc_id is not None:
        return {'code': ReturnCode.not_such_doc_id, 'err_msg': f'不存在的doc_id={doc_id}'}
    file_bytes = s3API.read_file(object_key=object_key)
    return create_doc_and_parse(file_name, file_bytes, ext_id=ext_id)
