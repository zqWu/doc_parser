docker rm -f doc_parser_ocr 2>/dev/null

docker run -ti \
--security-opt seccomp=unconfined \
--net=host \
--gpus=all \
--ipc=host \
-v $PWD:/ws \
--name doc_parser_ocr \
doc_parser_ocr:runtime_v2 bash startup.sh
