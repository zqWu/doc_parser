import io
import pathlib

import cv2
import numpy as np
from PIL import Image
from fastapi import FastAPI, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from utils.logger import get_logger
from table import table_to_html, image_to_table_cell
from table.table_api import table_to_md
from utils.handstotable_utils import table_cell_to_hot_data, HandsontableData, hot_data_2_table_cell
from utils.table_cell_utils import table_cell_to_html, table_cell_to_md

logger = get_logger(__name__)
app = FastAPI()
# cors
app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

support_ext = ['.jpg', '.jpeg', '.png']
app.mount("/static", StaticFiles(directory="http_server/static"), name="static")


@app.get('/ruok', summary='查询 server alive')
async def ruok():
    logger.debug(f'imok')
    return {'result': 'imok'}


async def _file_to_cv2(file: UploadFile):
    contents = await file.read()
    pil_image = Image.open(io.BytesIO(contents))
    cv2_img = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
    return cv2_img


@app.post('/api/img_to_html', summary='上传文件, 得到html. 支持 .jpg, .jpeg, .png')
async def api_img_to_html(file: UploadFile):
    logger.debug(f'api_img_to_html, name={file.filename}')
    if pathlib.Path(file.filename).suffix not in support_ext:
        return {'error': f'仅仅支持{support_ext}'}

    cv2_img = await _file_to_cv2(file)
    wire_type, content = table_to_html(cv2_img)
    return {'wire_type': wire_type, 'html': content}


@app.post('/api/img_to_md', summary='上传文件, 得到markdown. 支持 .jpg, .jpeg, .png')
async def api_img_to_md(file: UploadFile):
    logger.debug(f'api_img_to_md, name={file.filename}')
    if pathlib.Path(file.filename).suffix not in support_ext:
        return {'error': f'仅仅支持{support_ext}'}

    cv2_img = await _file_to_cv2(file)
    wire_type, content = table_to_md(cv2_img)
    return {'wire_type': wire_type, 'md': content}


@app.post('/api/img_to_hot', summary='上传文件, 得到 handsontable 数据结构. 支持 .jpg, .jpeg, .png')
async def api_img_to_hot(file: UploadFile):
    logger.debug(f'api_img_to_hot, name={file.filename}')
    if pathlib.Path(file.filename).suffix not in support_ext:
        return {'error': f'仅仅支持{support_ext}'}

    cv2_img = await _file_to_cv2(file)

    result_wire_type, table_cells = image_to_table_cell(cv2_img, wire_type='auto')
    if table_cells is None:
        return {'error': f'无法识别该图片'}
    hot_data = table_cell_to_hot_data(table_cells)
    return hot_data


@app.post('/api/hot_to_html', summary='handsontable数据 -> html')
async def api_hot_to_html(hot_data: HandsontableData):
    logger.debug(f'api_hot_to_html, data={hot_data}')
    table_cells = hot_data_2_table_cell(hot_data)
    html_str = table_cell_to_html(table_cells)
    return html_str


@app.post('/api/hot_to_md', summary='handsontable数据 -> markdown')
async def api_hot_to_md(hot_data: HandsontableData):
    logger.debug(f'api_hot_to_md, data={hot_data}')
    table_cells = hot_data_2_table_cell(hot_data)
    md_str = table_cell_to_md(table_cells)
    return md_str


if __name__ == '__main__':
    import uvicorn

    print(__name__)
    uvicorn.run('rest_api:app', host='0.0.0.0', port=22010, workers=1)
    # debug 时会运行2个, 不知道 why
    # 但是命令行则正常: uvicorn rest_api:app --host 0.0.0.0 --port 22010 --workers 1
