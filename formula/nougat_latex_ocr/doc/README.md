# 启动运行

```shell
# 服务器对应的完整程序存储位置：
cd /data/ruanjuquan/formula_ocr/NougatLaTexOCRDemo

# 激活虚拟环境
conda activate nougat_latexocr_py310

# 后台运行并记录日志信息
nohup uvicorn http_server.rest_api:app --host 0.0.0.0 --port 22007 --reload > latex_ocr.log &

# 查看rest_api服务的运行进程信息
ps -ef|grep rest_api
```

**接口文档的界面调试入口**：http://172.16.200.10:22007/docs

