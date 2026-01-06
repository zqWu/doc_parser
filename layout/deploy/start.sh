docker rm -f doc_ai_v1 2>/dev/null

docker run -ti --rm \
--gpus=all \
--ipc=host \
-p 22002:22002 \
--name doc_ai_v1 \
-v $PWD:/root/doc_ai_v1/v1_one_service_per_model \
-v ~/.paddleocr:/root/.paddleocr \
-w /root/doc_ai_v1/v1_one_service_per_model \
--entrypoint /root/doc_ai_v1/v1_one_service_per_model/entrypoint.sh \
doc_ai_v1:v0.2 bash
