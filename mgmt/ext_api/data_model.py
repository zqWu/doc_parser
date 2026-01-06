from typing import Any

import requests

from logger import get_logger

logger = get_logger(__name__)


class ComponentAPI:
    default_credential = 1.00
    api_timeout = 20  # timeout 不能太小, 整页表格解析很耗时

    def __init__(self, api_url, timeout=api_timeout):
        self.api_url = api_url
        self.timeout = timeout

    def parse_image(self, cv2_image) -> (Any, float):
        """
        :param cv2_image: cv2 image, eg nparray or sth
        :return (Any, confidence)
        """
        raise 'TODO'

    def ruok_may_throw(self):
        print(f'figure_api {self.api_url}')
        return requests.get(f'{self.api_url}/ruok/', timeout=5)

    def ruok(self) -> bool:
        try:
            r = self.ruok_may_throw()
            return r.status_code == 200
        except Exception as ex:
            # traceback.print_exc()
            logger.error(f'{type(self).__name__} ruok fail')
        return False
