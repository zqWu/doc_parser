from fastapi import FastAPI, Request, UploadFile
from fastapi.responses import JSONResponse
from transformers import VisionEncoderDecoderModel
from transformers.models.nougat import NougatTokenizerFast
from nougat_latex import NougatLaTexProcessor
import uvicorn
from loguru import logger
from io import BytesIO
from argparse import ArgumentParser
from fastapi.middleware.cors import CORSMiddleware
from api import run_nougat_latex_api
import traceback

model = None
tokenizer = None
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)


# 在应用程序启动时执行的异步函数,加载模型和分词器
@app.on_event('startup')
async def load_model_tokenizer():
    global model, tokenizer, latex_processor

    if model is None or tokenizer is None:
        logger.info('Loading model and tokenizer...')
        pretrained_model_name_or_path = "nougat_latex/model/nougat-latex-base"
        # init model
        model = VisionEncoderDecoderModel.from_pretrained(pretrained_model_name_or_path)
        # init processor
        tokenizer = NougatTokenizerFast.from_pretrained(pretrained_model_name_or_path)
        latex_processor = NougatLaTexProcessor.from_pretrained(pretrained_model_name_or_path)
        logger.info('Model and tokenizer loaded.')
    else:
        logger.info('Model and tokenizer already loaded.')


# 用于检测服务是否存活
@app.get('/ruok')
async def ruok():
    logger.info(f"imok")
    return {"result": "imok"}


@app.post('/api/formula', summary="上传公式图片, 返回Markdown的LaTeX源码")
async def formula_parser(image: UploadFile):
    global model, tokenizer, latex_processor
    try:
        contents = await image.read()
        img = BytesIO(contents)

        # 公式识别【返回LaTex源码和置信度】
        formula, score = run_nougat_latex_api(model, tokenizer, latex_processor, img)
        return JSONResponse(status_code=200, content={'status': 'success', 'formula': formula, 'score': score})

    except Exception as e:
        logger.error(traceback.format_exception(e.__traceback__))
        return JSONResponse(status_code=400, content={'status': 'error', 'message': str(e)})


if __name__ == "__main__":
    parser = ArgumentParser(description="Formulas Recognition")
    parser.add_argument("--port", type=int, default=22007)
    args = parser.parse_args()
    uvicorn.run(app, host="0.0.0.0", port=args.port)