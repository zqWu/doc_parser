# 部署说明
`环境：[Python 3.7+]`

```shell
# （配置conda环境，下载Anaconda）创建虚拟环境
conda create -n latexocr_py310 python=3.10

# 激活虚拟环境
conda activate latexocr_py310

# 查看所有虚拟环境
conda info --envs

# 删除虚拟环境
conda remove -n latexocr_py310 --all
```

**依赖**：
```shell
pip install -r requirements.txt

# CPU版PyTorch
# pytorch与torchvision版本对应：https://pytorch.org/get-started/previous-versions/
pip install torch==1.11.0 torchvision==0.12.0 torchaudio==0.11.0 -i https://pypi.tuna.tsinghua.edu.cn/simple
```

# 模型文件说明

**下载模型的权重文件**：https://github.com/lukas-blecher/LaTeX-OCR/releases

**权重文件的存放位置**：pix2tex/model/checkpoints
```bash
pix2tex
├── model
│  └── checkpoints
│      ├── image_resizer.pth
│      └── weights.pth
└── ...
```

