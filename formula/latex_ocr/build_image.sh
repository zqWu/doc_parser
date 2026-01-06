#!/usr/bin/env bash

cd $(dirname "$BASH_SOURCE")

# 第一阶段 构建环境
docker build --target formula_builder -t doc_parser_latex_ocr_formula:formula_builder .

# 第二阶段 构建应用
docker build --target formula_prd -t doc_parser_latex_ocr_formula:v1.0 .