#!/usr/bin/env bash

docker rm -f doc_parser_ocr 2>/dev/null
docker run -ti --rm --name=doc_parser_ocr --gpus=all --ipc=host -p 22008:22008 doc_parser_ocr:v1.0
