#!/usr/bin/env bash

#source /root/.bashrc

__conda_setup="$('/root/miniconda3/bin/conda' 'shell.bash' 'hook' 2> /dev/null)"
if [ $? -eq 0 ]; then
    eval "$__conda_setup"
else
    if [ -f "/root/miniconda3/etc/profile.d/conda.sh" ]; then
        . "/root/miniconda3/etc/profile.d/conda.sh"
    else
        export PATH="/root/miniconda3/bin:$PATH"
    fi
fi
unset __conda_setup

eval "$(conda shell.bash hook)"
conda activate doc_ai_v1

conda activate doc_parser_layout

uvicorn http_server.rest_api:app --reload --host 0.0.0.0 --port 22002 --workers 1
