#!/usr/bin/env bash

# 本地运行服务
# 在项目根目录下运行
cd $(dirname "$BASH_SOURCE")

eval "$(conda shell.bash hook)"
conda activate doc_parser_layout

CUDA_VISIBLE_DEVICES=6 uvicorn http_server.rest_api:app --host 0.0.0.0 --port 22002 --workers 1
