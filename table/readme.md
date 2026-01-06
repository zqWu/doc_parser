# 解析 表格

- 额外需要准备的镜像文件
	- lvl_0/lineless_table_structure_rec/hf_tatr
	- 下载 https://huggingface.co/microsoft/table-transformer-structure-recognition-v1.1-all

# project structure

```text
tree -L 1
.
├── data_model.py       # 通用数据模型
├── image_src       	# 存放测试用的有线/无线表格
├── table               # 表格 api 
├── text_ocr            # 文本识别
├── utils               # 工具方法
├── wired_table         # 处理有线表格
└── wireless_table      # 处理无线表格

```