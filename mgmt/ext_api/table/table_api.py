from dataclasses import dataclass
from io import BytesIO
from typing import Any, List, Optional

import cv2
import requests

from ext_api.data_model import ComponentAPI


@dataclass
class HandsontableData:
    allCells: List[List[Optional[str]]]
    allCellsInfo: List[dict]
    mergedCells: List[dict]


class TableAPI(ComponentAPI):
    api_url = 'http://172.16.200.10:22010'

    def __init__(self):
        super().__init__(TableAPI.api_url)

    def parse_image(self, cv2_image) -> (Any, float):
        _, img_encoded = cv2.imencode('.png', cv2_image)
        image_bytes = img_encoded.tobytes()
        image_file = BytesIO(image_bytes)
        url = self.api_url + '/api/img_to_hot'
        files = [('file', ('image_names.png', image_file))]
        r = requests.post(url=url, files=files, timeout=self.timeout)
        result = r.json()
        # return result['md'], self.default_credential
        return result, self.default_credential

    # def hot_to_md(self, hot_data: HandsontableData):
    #     url = self.api_url + '/api/hot_to_md'
    #     r = requests.post(url=url, data=hot_data)

    def img_to_md(self, cv2_image) -> (str, float):
        _, img_encoded = cv2.imencode('.png', cv2_image)
        image_bytes = img_encoded.tobytes()
        image_file = BytesIO(image_bytes)
        url = self.api_url + '/api/img_to_md'
        files = [('file', ('image_names.png', image_file))]
        r = requests.post(url=url, files=files, timeout=self.timeout)
        result = r.json()
        return result['md'], self.default_credential


def test_1():
    img_file = 'demo.png'
    cv2_image = cv2.imread(img_file)
    api_client = TableAPI()
    text, confidence = api_client.parse_image(cv2_image)
    print(text)


def test_ruok():
    api_client = TableAPI()
    ruok = api_client.ruok()
    print(ruok)


if __name__ == '__main__':
    test_ruok()
    test_1()
