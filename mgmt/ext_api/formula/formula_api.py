from io import BytesIO
from typing import Any

import cv2
import requests

from ext_api.data_model import ComponentAPI


class FormulaAPI(ComponentAPI):
    api_url = 'http://172.16.200.10:22007'

    def __init__(self):
        super().__init__(FormulaAPI.api_url)

    def parse_image(self, cv2_image) -> (Any, float):
        _, img_encoded = cv2.imencode('.png', cv2_image)
        image_bytes = img_encoded.tobytes()
        image_file = BytesIO(image_bytes)
        url = self.api_url + '/api/formula'
        files = [('image', ('image_names.png', image_file))]
        r = requests.post(url=url, files=files, timeout=self.timeout)
        result = r.json()
        if result['status'] == 'success':
            formula = result['formula']
            # 因为通过json进行了传递, 所以需要进行一些 decode
            formula = formula.replace("\\\\", "\\")
            return formula, self.default_credential
        else:
            return '', 0.0


def test_1():
    img_file = 'demo_1.png'
    cv2_image = cv2.imread(img_file)
    api_client = FormulaAPI()
    text, confidence = api_client.parse_image(cv2_image)
    print(text)


def test_ruok():
    api_client = FormulaAPI()
    ruok = api_client.ruok()
    print(ruok)


if __name__ == '__main__':
    test_ruok()
    test_1()
