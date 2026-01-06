import pathlib
from typing import List

import uvicorn
from fastapi import FastAPI, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from ext_api import api_alive
from file_group.data_model import PageInfo
from logger import get_logger
from service import QueueProducer
from service.doc_id_mgmt import DocIdMgmt
from service.service import (
    create_doc_and_parse,
    get_parse_info,
    update_page_info,
    retry_when_fail,
    doc_parse_confirm,
    get_doc_md,
    create_from_s3,
    delete_doc,
    get_doc_chunk, ReturnCode
)

logger = get_logger(__name__)

app = FastAPI()
# cors
app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'])


@app.get('/api/ruok')
async def ruok():
    return 'imok'


@app.get('/api/server_status', summary='查询系统状态')
async def server_status():
    logger.debug(f'server_status')
    result = api_alive()
    return result


@app.post('/api/create_from_file', summary='上传文件, 得到 doc_id. 支持 jpg, jpeg, png, pdf')
async def _create_from_file(file: UploadFile):
    logger.debug(f'upload_file, name={file.filename}')
    support_ext = ['.jpg', '.jpeg', '.png', '.pdf']
    if pathlib.Path(file.filename).suffix not in support_ext:
        return {'error': f'仅仅支持{support_ext}'}

    return create_doc_and_parse(file.filename, file.file.read())


@app.post('/api/retry/doc_id', summary='失败重试, 如果之前处理成功则重新处理一次')
async def _retry_when_fail(doc_id: str):
    return retry_when_fail(doc_id)


@app.get('/api/list_doc_id', summary='查询所有doc_id')
async def doc_id_list():
    return DocIdMgmt.list_doc_id()


@app.get('/api/in_process_list', summary='查询正在处理的 doc_id')
async def doc_id_list():
    return list(QueueProducer.in_processing)


@app.get('/api/parse_info/doc_id/{doc_id}', summary='查询文档解析结果')
async def _parse_info_of_doc_id(doc_id: str):
    return get_parse_info(doc_id)


@app.delete('/api/doc_id/{doc_id}', summary='删除doc以及该doc的一切相关信息')
async def _delete_doc(doc_id: str):
    return delete_doc(doc_id)


@app.post('/api/page_info', summary='修改 page-info')
async def _update_page_info(page_info: PageInfo):
    return update_page_info(page_info)


@app.post('/api/page_info/batch', summary='批量修改 page-info')
async def _batch_update_page_info(page_info_list: List[PageInfo]):
    return update_page_info(page_info_list)


@app.post('/api/parse_confirm/doc_id', summary='生成md/chunks')
async def _doc_parse_confirm(doc_id: str):
    return doc_parse_confirm(doc_id)


@app.get('/api/doc_md/doc_id/{doc_id}', summary='查询文档md, 返回 {code, err_msg, data}')
async def _get_doc_md(doc_id: str):
    return get_doc_md(doc_id)


@app.get('/api/doc_chunk/doc_id/{doc_id}', summary='查询文档chunk, {code, err_msg, data}')
async def _get_doc_chunk(doc_id: str):
    logger.debug(f'get_doc_chunk, doc_id={doc_id}')
    return get_doc_chunk(doc_id)


@app.get('/api/____________________以下提供产品对接专用接口____________________', summary='以下提供产品对接专用接口')
async def _stop_invoke_():
    return '不要再调啦!'


@app.post('/api/create_from_s3', summary='从s3初始化一份FileGroup')
async def _create_from_s3(object_key: str, file_name: str, ext_id: str):
    logger.debug(f'create_from_s3, object_key={object_key}, file_name={file_name}')
    return create_from_s3(object_key, file_name, ext_id)


@app.get('/api/parse_info/ext_id/{ext_id}', summary='查询文档解析结果, {code, err_msg, data}')
async def get_parse_info_2(ext_id: str):
    doc_id = DocIdMgmt.get_doc_id_by_ext_id(ext_id)
    if doc_id is None:
        return {'code': ReturnCode.not_such_doc_id, 'err_msg': f'未找到 {ext_id}相关的文档'}
    return get_parse_info(doc_id)


@app.post('/api/parse_confirm/ext_id', summary='生成md/chunks')
async def doc_parse_confirm_2(ext_id: str):
    doc_id = DocIdMgmt.get_doc_id_by_ext_id(ext_id)
    if doc_id is None:
        return {'code': ReturnCode.not_such_doc_id, 'err_msg': f'未找到 {ext_id}相关的文档'}
    return doc_parse_confirm(doc_id)


@app.get('/api/doc_md/ext_id/{ext_id}', summary='查询文档md, {code, err_msg, data}')
async def get_doc_md_2(ext_id: str):
    logger.debug(f'get_doc_md_2, ext_id={ext_id}')
    doc_id = DocIdMgmt.get_doc_id_by_ext_id(ext_id)
    if doc_id is None:
        return {'code': ReturnCode.not_such_doc_id, 'err_msg': f'未找到 {ext_id}相关的文档'}
    return get_doc_md(doc_id)


@app.get('/api/doc_chunk/ext_id/{ext_id}', summary='查询文档chunk, {code, err_msg, data}')
async def _get_doc_chunk_2(ext_id: str):
    logger.debug(f'_get_doc_chunk_2, ext_id={ext_id}')
    doc_id = DocIdMgmt.get_doc_id_by_ext_id(ext_id)
    if doc_id is None:
        return {'code': ReturnCode.not_such_doc_id, 'err_msg': f'未找到 {ext_id}相关的文档'}
    return get_doc_chunk(doc_id)


@app.post('/api/retry/ext_id', summary='强制重试, 之前失败:继续. 之前处理成功, 重新处理一次')
async def _retry_when_fail_2(ext_id: str):
    doc_id = DocIdMgmt.get_doc_id_by_ext_id(ext_id)
    if doc_id is None:
        return {'code': ReturnCode.not_such_doc_id, 'err_msg': f'未找到 {ext_id}相关的文档'}
    return retry_when_fail(doc_id)


if __name__ == '__main__':
    print(__name__)
    uvicorn.run('rest_api:app', host='0.0.0.0', port=22006, workers=1)
    # uvicorn http_server.rest_api:app --host 0.0.0.0 --port 22006 --workers 1
