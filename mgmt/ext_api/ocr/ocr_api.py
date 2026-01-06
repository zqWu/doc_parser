from datetime import datetime
from io import BytesIO
from typing import List, Any

import cv2
import requests

from ext_api import ComponentAPI


class OcrAPI(ComponentAPI):
    api_url = 'http://172.16.200.10:22008'

    def __init__(self):
        super().__init__(OcrAPI.api_url)

    def parse_image(self, cv2_image) -> (Any, float):
        return self.parse_image_v1(cv2_image)

    def parse_image_v1(self, cv2_image) -> (Any, float):
        _, img_encoded = cv2.imencode('.png', cv2_image)
        image_bytes = img_encoded.tobytes()
        image_file = BytesIO(image_bytes)
        url = self.api_url + '/api/img_ocr'
        files = [('file', ('image_names.png', image_file))]
        r = requests.post(url=url, files=files)
        result = r.json()  # text, score, h_max, h_min
        return result['text'], result['score']
        # return (result['text'], result['h_max'], result['h_min']), result['score']

    def parse_image_v2(self, cv2_image) -> (Any, float):
        _, img_encoded = cv2.imencode('.png', cv2_image)
        image_bytes = img_encoded.tobytes()
        image_file = BytesIO(image_bytes)
        url = self.api_url + '/api/new_img_ocr'
        files = [('file', ('image_names.png', image_file))]
        r = requests.post(url=url, files=files)
        result = r.json()  # bbox, text, score
        return (result['text'], result['h_max'], result['h_min']), result['score']

    def det_and_extra(self, cv2_image) -> List:
        _, img_encoded = cv2.imencode('.png', cv2_image)
        image_bytes = img_encoded.tobytes()
        image_file = BytesIO(image_bytes)
        url = self.api_url + '/api/det_and_extra'
        files = [('file', ('image_names.png', image_file))]
        r = requests.post(url=url, files=files, timeout=self.timeout)
        result = r.json()
        # [
        #  [ [coordinate array], (text, score)],
        #  [ [coordinate array], (text, score)],
        # ]
        return result


def test_parse_image_v1():
    img_file = 'demo.png'
    cv2_image = cv2.imread(img_file)
    api_client = OcrAPI()
    t_begin = datetime.now()
    text, score = api_client.parse_image_v1(cv2_image)
    t_cost = datetime.now() - t_begin
    print(f'[{text}], score={score}, t_cost={t_cost.total_seconds()}')


def test_parse_image_v2():
    img_file = 'demo.png'
    cv2_image = cv2.imread(img_file)
    api_client = OcrAPI()
    t_begin = datetime.now()
    (text, h_max, h_min), score = api_client.parse_image_v2(cv2_image)
    t_cost = datetime.now() - t_begin
    print(f'[{text}], h=[{h_min} - {h_max}], score={score}, t_cost={t_cost.total_seconds()}')


def test_det_and_extra():
    img_file = 'demo2.png'
    cv2_image = cv2.imread(img_file)
    api_client = OcrAPI()
    t_begin = datetime.now()
    result = api_client.det_and_extra(cv2_image)
    t_cost = datetime.now() - t_begin
    print(result)


def test_ruok():
    api_client = OcrAPI()
    ruok = api_client.ruok()
    print(ruok)


if __name__ == '__main__':
    # test_ruok()
    # test_parse_image_v1()
    # test_parse_image_v2()
    test_det_and_extra()
