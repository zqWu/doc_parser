import io
import pathlib
import time

import cv2
import numpy as np
from PIL import Image
from fastapi import FastAPI, UploadFile, Response, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from http_server.util import predict_json
from logger import get_logger
from organizer.doclaynet_config import doclaynet_labels
from organizer.page_element_viewer import view_layout_from_bytes, predict_label
from predictor.predictor_pool import PredictorPool

logger = get_logger(__name__)

app = FastAPI()
predictor_pool = PredictorPool()

# cors
app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 定义一个中间件函数
@app.middleware("http")
async def add_cost_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    end_time = time.time()
    cost_time = (end_time - start_time) * 1000
    response.headers["X-Cost-Time"] = str(cost_time)
    return response


async def _file_to_cv2(file: UploadFile):
    contents = await file.read()
    pil_image = Image.open(io.BytesIO(contents))
    cv2_img = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
    return cv2_img


@app.get('/ruok')
async def ruok():
    logger.debug(f'imok')
    return 'imok'


@app.get('/api/info', summary='所有支持的label')
async def info():
    return predictor_pool.get_info()


@app.get('/api/labels', summary='所有支持的label')
async def labels():
    logger.debug(f'labels')
    return doclaynet_labels


@app.post('/api/img_to_layout_tree', summary='上传图片得到 LayoutTree')
async def img_to_layout_tree(file: UploadFile):
    logger.debug(f'img_to_layout_tree, process file ={file.filename}')
    support_ext = ['.jpg', '.jpeg', '.png']
    if pathlib.Path(file.filename).suffix not in support_ext:
        return {'error': f'仅仅支持{support_ext}'}

    img = await _file_to_cv2(file)
    predictor = await predictor_pool.require_predictor()
    try:
        result = predict_json(img, predictor)
        # return result
        json_compatible_item_data = jsonable_encoder(result)
        return JSONResponse(content=json_compatible_item_data)
    except Exception as ex:
        logger.error(f'img_to_layout_tree fail {ex}')
    finally:
        predictor_pool.release_predictor(predictor)


@app.post('/debug_api/layout_analyze', summary='debug: 上传单张图片, 布局分析')
async def layout_analyze(file: UploadFile):
    logger.debug(f'layout_analyze, name={file.filename}')
    support_ext = ['.jpg', '.jpeg', '.png']
    if pathlib.Path(file.filename).suffix not in support_ext:
        return {'error': f'仅仅支持{support_ext}'}

    predictor = await predictor_pool.require_predictor()
    try:
        byte_im = view_layout_from_bytes(file.file.read(), predictor)
        return Response(content=byte_im, media_type="image/png")
    except Exception as ex:
        logger.error(f'layout_analyze fail {ex}')
    finally:
        predictor_pool.release_predictor(predictor)


@app.post('/api/auto_label', summary='label-studio 自动标注的接口')
async def auto_label(file: UploadFile):
    logger.debug(f'predict_label')
    support_ext = ['.jpg', '.jpeg', '.png']
    if pathlib.Path(file.filename).suffix not in support_ext:
        return {'error': f'仅仅支持{support_ext}'}

    predictor = await predictor_pool.require_predictor()
    result = None
    try:
        result = predict_label(file.file.read(), predictor)
    except Exception as ex:
        logger.error(f'auto_label fail {ex}')
    finally:
        predictor_pool.release_predictor(predictor)

    return result


if __name__ == '__main__':
    import uvicorn

    print(__name__)
    uvicorn.run('rest_api:app', host='0.0.0.0', port=22002, workers=1)
