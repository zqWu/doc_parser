# 安装说明
- https://aistudio.baidu.com/modelsdetail/270/intro
- https://www.paddlepaddle.org.cn/install/quick?docurl=/documentation/docs/zh/install/pip/linux-pip.html
- 版本关系 https://www.paddlepaddle.org.cn/install/quick?docurl=/documentation/docs/zh/install/pip/linux-pip.html
- 遇到的问题 https://github.com/PaddlePaddle/PaddleOCR/issues/10760


## cuda=11.7, cuDNN=v8.4.1, paddlepaddle-gpu==2.6.0 (官方配置)
- cudnn的安装 使用 .tar, 不要使用 .deb
- 不要升级任何版本, 这个是尝试了很久才ok的
- 在docker版本中部署成功

```bash
conda create -n doc_parser_ocr_v2 python=3.7 -y
conda activate doc_parser_ocr_v2

conda install cudatoolkit=11.7.0 -c conda-forge -y
conda install cudnn=8.4.1 -c conda-forge -y

pip install paddlepaddle-gpu==2.6.0.post117 -f https://www.paddlepaddle.org.cn/whl/linux/mkl/avx/stable.html
pip install paddleocr==2.7.0.3

pip install PyMuPDF==1.20.2 uvicorn==0.24.0.post1 python-multipart==0.0.6 fastapi==0.104.1 requests
```