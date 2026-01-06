#!/usr/bin/env bash

# 切换到脚本所在项目根目录
cd $(dirname "$BASH_SOURCE")

# 加载conda环境设置
eval "$(conda shell.bash hook)"
# 激活特定的conda环境
conda activate texteller_latexocr_py310

# 启动一个独立的、不会因控制终端关闭而停止的UVicorn服务器，用于运行FastAPI应用程序。
# 参数说明:
# --host 0.0.0.0: 服务器绑定的IP地址，0.0.0.0表示绑定所有可用网络接口。
# --port 22007: 服务器监听的端口号。
# --workers 1: 使用的worker进程数，这里设置为1，表示不使用多进程。
# --reload: 启用自动重载，当检测到代码变化时自动重新加载应用。
# > latex_ocr.log: 将服务器输出重定向到latex_ocr.log文件，避免终端输出过多信息。
# &: 将命令放入后台执行。
nohup uvicorn http_server.rest_api:app --host 0.0.0.0 --port 22007 --workers 1 --reload > latex_ocr.log &
