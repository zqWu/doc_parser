#!/usr/bin/env bash

# in project root dir
cd $(dirname "$BASH_SOURCE")

eval "$(conda shell.bash hook)"
conda activate doc_parser_ocr

# 选择内存占用最小的 gpu进行使用
export CUDA_VISIBLE_DEVICES=$(nvidia-smi --query-gpu=memory.free,index --format=csv,nounits,noheader | sort -nr | head -1 | awk '{ print $NF }')
echo "CUDA_VISIBLE_DEVICES=$CUDA_VISIBLE_DEVICES"

uvicorn http_server.rest_api:app --host 0.0.0.0 --port 22008 --workers 1
