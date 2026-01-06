from models.ocr_model.utils.api import inference
from models.ocr_model.model.TexTeller import TexTeller
from fastapi import FastAPI, UploadFile
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger
from argparse import ArgumentParser
import traceback
import uvicorn
import cv2
import numpy as np
import torch

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

# 用于检测服务是否存活
@app.get('/ruok')
async def ruok():
    logger.info(f"imok")
    return {"result": "imok"}

@app.post('/api/formula', summary="上传公式图片, 返回Markdown的LaTeX源码")
async def formula(image: UploadFile):
    try:
        # 读取上传的图像文件为numpy数组
        contents = await image.read()
        nparr = np.frombuffer(contents, np.uint8)
        image_np = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        logger.info('Loading model and tokenizer...')
        model = TexTeller.from_pretrained(model_path="models/checkpoint")
        tokenizer = TexTeller.get_tokenizer(tokenizer_path="models/checkpoint")
        logger.info('Model and tokenizer loaded.')

        device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
        logger.info(f"device:{device}")

        res = inference(model, tokenizer, [image_np], use_cuda=torch.cuda.is_available())
        return JSONResponse(status_code=200, content={'status': 'success', 'formula': res[0]})
    except Exception as e:
        logger.error(traceback.format_exception(e.__traceback__))
        return JSONResponse(status_code=400, content={'status': 'error', 'message': str(e)})


if __name__ == '__main__':
    parser = ArgumentParser(description="Formulas Recognition")
    parser.add_argument("--port", type=int, default=22007)
    args = parser.parse_args()
    uvicorn.run(app, host="0.0.0.0", port=args.port)