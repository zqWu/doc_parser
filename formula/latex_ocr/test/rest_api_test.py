import requests
import json

# url = "http://127.0.0.1:22007/api/formula/"
url = "http://172.16.200.10:22007/api/formula/"  # 服务器的公式识别接口
image_path = "examples/0000002.png"

files = {"image": open(image_path, 'rb')}

response = requests.post(url, files=files)
result = json.loads(response.text)
print(result)
# 处理反斜杠的转义字符---》得到LaTeX源码
print(result['formula'].replace("\\\\","\\"))