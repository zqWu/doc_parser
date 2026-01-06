# -*- coding: utf-8 -*-

import json

# 载入包
import requests

img_url = 'demo.png'
url = 'http://172.16.200.10:22010/api/img_to_md'
files = {'file': open(img_url, 'rb')}
values = {'bbox': [1, 2, 3, 4], 'extra': 'hehe'}
response = requests.post(url, files=files, data=values)
result = json.loads(response.text)
markdown = result['md']
print(markdown)
