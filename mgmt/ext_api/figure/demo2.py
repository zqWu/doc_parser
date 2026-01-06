from io import BytesIO

import cv2
import requests

url = 'http://120.132.117.123:9150/v1/deplot/uploadfile/'
headers = {'Content-Type': 'multipart/form-data'}

cv2_image = cv2.imread('demo_1.png')
_, img_encoded = cv2.imencode('.png', cv2_image)
image_bytes = img_encoded.tobytes()
image_file = BytesIO(image_bytes)

files = [('file', ('image_names.png', image_file))]
r = requests.post(url=url, files=files)
print(r.json())
print(r.request.headers['content-type'])
