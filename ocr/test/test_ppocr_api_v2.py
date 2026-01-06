import cv2

from api.ocr_api import OcrResult
from api.ppocr_api_v2 import PpocrApi
from test.run_test_case import run_all_test_case

ppocr_api = PpocrApi()


def test_one(image_name):
    cv2_img = cv2.imread(image_name)
    result: OcrResult = ppocr_api.process(cv2_img)
    print(result)


if __name__ == '__main__':
    # test_one(relative_path_in_root('test/test_case/eval_0.png'))
    run_all_test_case(ppocr_api)
