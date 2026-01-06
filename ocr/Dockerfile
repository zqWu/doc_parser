######## 阶段  构建环境 ########
FROM ubuntu:22.04 as builder

USER root
ENV PATH="/opt/miniconda/bin:$PATH"
ARG PATH="/opt/miniconda/bin:$PATH"

SHELL ["/bin/bash", "-c"]

WORKDIR /ws

# install miniconda
RUN \
    apt update -y \
    && apt install -y wget ffmpeg libsm6 libxext6 make gcc g++ \
    && wget http://nz2.archive.ubuntu.com/ubuntu/pool/main/o/openssl/libssl1.1_1.1.1f-1ubuntu2_amd64.deb -O libssl.deb \
    && dpkg -i libssl.deb && rm libssl.deb \
    \
    && wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh -O /tmp/miniconda-installer.sh \
    && bash /tmp/miniconda-installer.sh -b -p /opt/miniconda \
    && rm /tmp/miniconda-installer.sh

RUN conda init bash
RUN apt install -y swig
######## 阶段  构建环境 ########
# docker build --target builder -t doc_parser_ocr:builder .


# docker build --target prd -t doc_parser_ocr:v1.0 .
######## 阶段  构建应用 ########
FROM builder as prd
#SHELL ["/bin/bash", "-c"]
ADD . /ws
RUN conda env create -f environment.yml
RUN echo "conda activate doc_parser_ocr" >> ~/.bashrc
SHELL ["/bin/bash", "--login", "-c"]


EXPOSE 22008
ENTRYPOINT ["/ws/startup.sh"]
######## 阶段  构建应用 ########
