# 部署说明
`环境：[Python 3.10]`

```shell
# （配置conda环境，下载Anaconda）创建虚拟环境
conda create -n texteller_latexocr_py310 python=3.10

conda activate texteller_latexocr_py310

conda info --envs

conda remove -n texteller_latexocr_py310 --all
```

**依赖**：
```shell
pip install -r requirements.txt

# 服务器：GPU版PyTorch【CUDA>=12.0】
# pytorch与torchvision版本对应：https://pytorch.org/get-started/previous-versions/
pip install torch==2.1.1 torchvision==0.16.1 torchaudio==2.1.1 --index-url https://download.pytorch.org/whl/cu121
```

# 模型文件说明

**下载模型的权重文件**：
+ huggingface：https://huggingface.co/OleehyO/TexTeller

+ 国内镜像：https://hf-mirror.com/OleehyO/TexTeller

**权重文件的存放位置**：models/checkpoint
```bash
models
├── checkpoint
└── ...
```