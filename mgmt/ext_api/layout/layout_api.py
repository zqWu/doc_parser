from io import BytesIO
from typing import Any

import cv2
import requests

from ext_api.data_model import ComponentAPI


class LayoutAPI(ComponentAPI):
    api_url = 'http://172.16.200.10:22002'

    def __init__(self):
        super().__init__(LayoutAPI.api_url)

    def parse_image(self, cv2_image) -> (Any, float):
        _, img_encoded = cv2.imencode('.png', cv2_image)
        image_bytes = img_encoded.tobytes()
        image_file = BytesIO(image_bytes)
        url = self.api_url + '/api/img_to_layout_tree'
        files = [('file', ('image_names.png', image_file))]
        r = requests.post(url=url, files=files, timeout=self.timeout)
        # result = r.json()
        result = r.text
        return result, self.default_credential


def test_1():
    img_file = 'demo.png'
    cv2_image = cv2.imread(img_file)
    api_client = LayoutAPI()
    text, confidence = api_client.parse_image(cv2_image)
    print(text)


def test_ruok():
    api_client = LayoutAPI()
    ruok = api_client.ruok()
    print(ruok)


if __name__ == '__main__':
    test_ruok()
    test_1()
