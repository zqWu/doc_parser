import os
import pathlib

import requests

url = 'http://120.132.117.123:9150/v1/deplot/uploadfile/'
image_path = 'demo_1.png'

curr_dir = pathlib.Path(__file__).resolve().parent
f_abs = os.path.join(curr_dir, image_path)
files = [('file', open(f_abs, 'rb'))]
print(f"type(files[0]={type(files[0])}")
r = requests.post(url=url, files=files)
print(r.json())
print(r.request.headers['content-type'])
