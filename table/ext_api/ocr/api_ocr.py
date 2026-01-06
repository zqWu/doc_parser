import traceback
from dataclasses import dataclass
from io import BytesIO
from typing import List, Union

import cv2
import requests


@dataclass
class OcrRow:
    """ocr单行信息"""
    bbox: List[Union[int, float]]  # left, top, right, bottom
    text: str
    score: float


class OcrAPI:
    api_url = 'http://172.16.200.10:22008'
    headers = {'Content-type': 'application/json', 'Accept': 'text/plain'}

    def __init__(self):
        pass

    def to_text_may_throw(self, cv2_image) -> (str, float):
        _, img_encoded = cv2.imencode('.png', cv2_image)
        image_bytes = img_encoded.tobytes()
        image_file = BytesIO(image_bytes)
        url = self.api_url + '/api/v1/img_ocr'
        files = [('file', ('image_names.png', image_file))]
        r = requests.post(url=url, files=files)
        result = r.json()
        return result['text'], result['score']

    def det_and_extra(self, cv2_image) -> List[OcrRow]:
        _, img_encoded = cv2.imencode('.png', cv2_image)
        image_bytes = img_encoded.tobytes()
        image_file = BytesIO(image_bytes)
        url = self.api_url + '/api/v1/det_and_extra'
        files = [('file', ('image_names.png', image_file))]
        r = requests.post(url=url, files=files)
        result = r.json()
        rows = []
        for ele in result:
            rows.append(OcrRow(**ele))
        return rows

    def ruok(self) -> bool:
        print(f'TableAPI {self.api_url}')
        try:
            r = requests.get(f'{self.api_url}/ruok', timeout=5)
        except Exception as ex:
            traceback.print_exc()
            return False
        return r.status_code == 200


def test_img_ocr():
    img_file = 'demo.png'
    cv2_image = cv2.imread(img_file)
    api_client = OcrAPI()
    text, confidence = api_client.to_text_may_throw(cv2_image)
    print(text)


def test_ruok():
    api_client = OcrAPI()
    ruok = api_client.ruok()
    print(ruok)


def test_det_and_extra():
    img_file = 'demo.png'
    cv2_image = cv2.imread(img_file)
    api_client = OcrAPI()
    rows: List[OcrRow] = api_client.det_and_extra(cv2_image)
    print(rows)


if __name__ == '__main__':
    test_ruok()
    test_img_ocr()
    test_det_and_extra()
