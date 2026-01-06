import os.path
from io import BytesIO

import PIL.Image
from PIL import Image
from selenium import webdriver
from selenium.webdriver.chrome.webdriver import WebDriver
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement

from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

"""把html => 图片"""


# chromedriver 位于 path 文件夹内. 如 /usr/local/bin/chromedriver

def setup_driver() -> WebDriver:
    # options = webdriver.ChromeOptions()
    options = Options()
    options.add_argument('--verbose')
    options.add_argument('--no-sandbox')
    options.add_argument('--headless')
    options.add_argument('--ignore-certificate-errors')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-extensions')
    options.add_argument('--disable-gpu')
    ua = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36'
    options.add_argument(f'--user-agent={ua}')

    # return webdriver.Chrome(options=options)
    return webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)


driver = setup_driver()
# driver.set_window_size(1200, 1800)
driver.maximize_window()  # 有些图片要最大化才行


def get_table_img(file_path, save_path=None) -> PIL.Image.Image:
    dir_name = os.path.dirname(__file__)
    html_path = os.path.join(dir_name, file_path)
    local_html_path = f'file://{html_path}'
    driver.get(local_html_path)
    # 可选：等待一些时间确保页面加载完成
    # time.sleep(0.1)

    table: WebElement = driver.find_element(By.TAG_NAME, 'table')
    x, y, width, height = table.rect['x'], table.rect['y'], table.rect['width'], table.rect['height']
    margin = 5
    window: dict = driver.get_window_rect()  # x,y, width, height
    # 如果不够大, 调整窗口大小
    if x + width >= window['width'] or y + height >= window['height']:
        driver.set_window_size(x + width + 2 * margin, y + height + 2 * margin)

    # 截图 rectangle
    left, top = max(x - margin, 0), max(y - margin, 0)
    right, btm = x + width + margin, y + height + margin

    # 截图
    png = driver.get_screenshot_as_png()
    im = Image.open(BytesIO(png))
    im = im.crop((left, top, right, btm))
    if save_path is not None:
        im.save(save_path)
    return im


if __name__ == '__main__':
    table_img = get_table_img('../table/test/html/02.png.html', save_path='screenshot.png')
