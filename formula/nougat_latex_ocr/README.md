# 部署说明
`环境：[Python 3.7+]`

```shell
# （配置conda环境，下载Anaconda）创建虚拟环境
conda create -n nougat_latexocr_py310 python=3.10

# 激活虚拟环境
conda activate nougat_latexocr_py310

# 查看所有虚拟环境
conda info --envs

# 删除虚拟环境
conda remove -n nougat_latexocr_py310 --all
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
+ huggingface：https://huggingface.co/Norm/nougat-latex-base

+ 国内镜像：https://hf-mirror.com/Norm/nougat-latex-base

**权重文件的存放位置**：nougat_latex/model/nougat-latex-base
```bash
nougat_latex
├── model
│  └── nougat-latex-base
└── ...
```

# 源码分析---返回置信度
+ `model.generate()`方法源码分析:
    + 查看参数generation_config: Optional[GenerationConfig] = None
    + 查看GenerationConfig类属性`output_scores`返回每步(每个token)的预测分数
    + 将预测的每步(每个token)分数转换为概率，然后取每步(每个token)概率分布的最大概率值，最后计算(平均)置信度！
![img.png](picture/img1.png)
![img.png](picture/img2.png)
1. **转换为概率分布**：在计算每步(每个token)概率的最大值之前，确保将预测的每步(每个token)分数转换为有效的概率分布。这可以通过应用softmax函数来完成，确保所有概率都在0到1之间，并且总和为1
2. **取每步概率的最大值**：取每步(每个token)概率的最大值是为了找到模型在每个生成步骤中最有信心的预测结果
3. **计算(平均)置信度**：最后计算(平均)置信度是为了将每个生成步骤的置信度综合起来，以评估整个生成结果的质量和模型的置信度。平均置信度是一种简单的方法，但在实际应用中，可能需要根据具体情况进行调整或使用其他指标来更准确地评估置信度