#!/usr/bin/env bash

# 本地运行服务
# 在项目根目录下运行
cd $(dirname "$BASH_SOURCE")

eval "$(conda shell.bash hook)"
conda activate table_rec

# 选择内存占用最小的 gpu进行使用
export CUDA_VISIBLE_DEVICES=$(nvidia-smi --query-gpu=memory.free,index --format=csv,nounits,noheader | sort -nr | head -1 | awk '{ print $NF }')
echo "CUDA_VISIBLE_DEVICES=$CUDA_VISIBLE_DEVICES"

uvicorn http_server.rest_api:app --host 0.0.0.0 --port 22010 --workers 1
