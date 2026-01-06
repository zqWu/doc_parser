######## 阶段1: 构建环境 ########
# 使用ubuntu:22.04作为基础镜像，构建一个名为formula_builder的中间镜像
FROM ubuntu:22.04 as formula_builder

# 切换到root用户，设置环境变量PATH，包括Miniconda的路径
USER root
ENV PATH="/opt/miniconda/bin:$PATH"
ARG PATH="/opt/miniconda/bin:$PATH"

# 使用bash作为默认SHELL
SHELL ["/bin/bash", "-c"]

# 设置工作目录
WORKDIR /formula_ws

# 安装必要的软件包，包括wget、ffmpeg等，以及安装Miniconda
RUN \
    apt update -y \
    && apt install -y wget ffmpeg libsm6 libxext6 make gcc g++ \
    && wget http://nz2.archive.ubuntu.com/ubuntu/pool/main/o/openssl/libssl1.1_1.1.1f-1ubuntu2_amd64.deb -O libssl.deb \
    && dpkg -i libssl.deb && rm libssl.deb \
    \
    && wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh -O /tmp/miniconda-installer.sh \
    && bash /tmp/miniconda-installer.sh -b -p /opt/miniconda \
    && rm /tmp/miniconda-installer.sh

# 初始化conda
RUN conda init bash
# 安装swig
RUN apt install -y swig
######## 阶段1 构建环境结束 ########


######## 阶段2: 构建应用 ########
# 从formula_builder阶段继承，创建最终的运行镜像
FROM formula_builder as formula_prd
# 添加当前目录下的所有文件到容器的/formula_ws目录
ADD . /formula_ws
# 根据environment.yml创建conda环境
RUN conda env create -f environment.yml
# 将conda环境激活命令添加到用户的bashrc文件中
RUN echo "conda activate latexocr_py310" >> ~/.bashrc
# 设置使用登录shell，默认使用bash
SHELL ["/bin/bash", "--login", "-c"]

# 暴露端口22007
EXPOSE 22007
# 设置容器启动时执行的命令
ENTRYPOINT ["/formula_ws/startup.sh"]
######## 阶段2 构建应用结束 ########
