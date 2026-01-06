import api
from fastapi import FastAPI, Request, UploadFile
from fastapi.responses import JSONResponse
import uvicorn
from argparse import ArgumentParser
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger
from io import BytesIO
import traceback

app = FastAPI()

# 跨域访问设置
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


# 公式接口
@app.post('/api/formula', summary="上传公式图片, 返回Markdown的LaTeX源码")
async def formula_interface(image: UploadFile):
    try:
        contents = await image.read()
        img = BytesIO(contents)
        formula = api.formula_recogniztion(img)  # 调用API进行公式识别
        return JSONResponse(status_code=200, content={'status': 'success', 'formula': formula})  # 返回JSON格式的响应数据
    except Exception as e:
        logger.error(traceback.format_exception(e.__traceback__))  # 记录异常信息
        return JSONResponse(status_code=400, content={'status': 'error', 'message': str(e)})  # 返回JSON格式的错误响应数据


if __name__ == '__main__':
    parser = ArgumentParser(description='Formulas Recognition')
    parser.add_argument("--port", type=int, default=22007)
    args = parser.parse_args()
    uvicorn.run(app, host='0.0.0.0', port=args.port)