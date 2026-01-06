# -*- coding: utf-8 -*-

import json

# 载入包
import requests

img_url = 'demo.png'
url = 'http://172.16.200.10:22008/api/img_ocr'
files = {'file': open(img_url, 'rb')}
response = requests.post(url, files=files)
result = json.loads(response.text)
print(result)
