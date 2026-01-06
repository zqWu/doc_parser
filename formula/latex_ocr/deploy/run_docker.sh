#!/usr/bin/env bash

# 删除已存在的名为 doc_parser_latex_ocr_formula 的容器，如果存在的话，不报错
docker rm -f doc_parser_latex_ocr_formula 2>/dev/null

# 使用 docker 运行一个新的容器，命名为 doc_parser_latex_ocr_formula
# -ti: 保持容器的标准输入打开并分配一个伪TTY
# --rm: 容器停止时自动删除容器
# --ipc=host: 共享主机的IPC资源
# -p 22007:22007: 将主机的 22007 端口映射到容器的 22007 端口
# doc_parser_latex_ocr_formula:v1.0: 使用 doc_parser_latex_ocr_formula 这个镜像的 v1.0 版本
docker run -ti --rm --name=doc_parser_latex_ocr_formula --ipc=host -p 22007:22007 doc_parser_latex_ocr_formula:v1.0
