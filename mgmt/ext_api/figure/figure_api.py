from io import BytesIO
from typing import Any

import cv2
import requests

from ext_api.data_model import ComponentAPI


class FigureAPI(ComponentAPI):
    api_url = 'http://120.132.117.123:9150'

    def __init__(self):
        super().__init__(FigureAPI.api_url)

    def parse_image(self, cv2_image) -> (Any, float):
        _, img_encoded = cv2.imencode('.png', cv2_image)
        image_bytes = img_encoded.tobytes()
        image_file = BytesIO(image_bytes)
        url = self.api_url + '/v1/deplot/uploadfile/'
        files = [('file', ('image_names.png', image_file))]
        r = requests.post(url=url, files=files, timeout=self.timeout)
        result = r.json()
        return result['data'], self.default_credential


def test_1():
    img_file = 'demo_1.png'
    cv2_image = cv2.imread(img_file)
    api_client = FigureAPI()
    text, confidence = api_client.parse_image(cv2_image)
    print(text)


def test_ruok():
    api_client = FigureAPI()
    ruok = api_client.ruok()
    print(ruok)


if __name__ == '__main__':
    test_ruok()
    test_1()
