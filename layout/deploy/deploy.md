# 条件

- ubuntu22.04

# 准备工作-1 (容器内)
- 安装 python38, miniconda
- 配置 pip 等

```bash
apt update -y
apt install wget vim git -y

# pip install pytesseract # 这个在 conda env下安装, 已经放到 requirements.txt中

# 这个包是解决 libssl.so.1.1
wget http://nz2.archive.ubuntu.com/ubuntu/pool/main/o/openssl/libssl1.1_1.1.1f-1ubuntu2.20_amd64.deb
sudo dpkg -i libssl1.1_1.1.1f-1ubuntu2.20_amd64.deb
# 这个包是解决 libGL.so.1
apt-get update && apt-get install ffmpeg libsm6 libxext6 -y

wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh -O /opt/miniconda-installer.sh
mkdir /root/.pip && printf '[global]\nindex-url = https://pypi.tuna.tsinghua.edu.cn/simple \n' > /root/.pip/pip.conf
```


## 配置 conda env doc_ai_v1 (容器内)

```bash
conda init bash
conda create --name doc_ai_v1 python=3.8
conda activate doc_ai_v1
```

## 安装  torch / torchvision

```bash
conda activate doc_ai_v1
pip install torch==1.9.0+cu111 torchvision==0.10.0+cu111 -f https://download.pytorch.org/whl/torch_stable.html 
```

## 安装 detectron2 (容器内), 需要在 torch之后安装

```bash
# cd 到项目根目录
git clone -b ppwwyyxx-patch-6 https://github.com/facebookresearch/detectron2.git
pip install -e detectron2
pip install -r requirements.txt

# 覆盖版本
pip install Pillow==9.5.0
```

## 启动
```bash
./startup.sh
```