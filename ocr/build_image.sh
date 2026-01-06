#!/usr/bin/env bash

cd $(dirname "$BASH_SOURCE")

# 第一阶段 构建环境
docker build --target builder -t doc_parser_ocr:builder .

# 第二阶段 构建应用
docker build --target prd -t doc_parser_ocr:v1.0 .
