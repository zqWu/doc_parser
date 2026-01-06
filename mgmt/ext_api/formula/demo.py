import requests
import json

url = "http://172.16.200.10:22007/api/formula"  # 服务器的公式识别接口
image_path = "demo_1.png"

files = {"image": open(image_path, 'rb')}

response = requests.post(url, files=files)
print(response)
result = json.loads(response.text)
print(result)
