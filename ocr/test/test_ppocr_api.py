from os import path

import numpy as np
from PIL import Image

import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from api.ppocr_api import extract_words_in_image


def get_abs_path(basename):
    return path.join(path.dirname(__file__), basename)


def test_one(image_name):
    abs_file = get_abs_path(image_name)
    image = Image.open(abs_file)
    image_np = np.array(image)
    txt, confidence, font_height = extract_words_in_image(image_np)
    print(f'\nimage_name={image_name}, confidence={confidence}, text: \n{txt}, font_height={font_height}')
    assert len(txt) > 0, f'error in extracting text from {image_name}'


def test_many():
    image_names = [
        'ch_many_1.png',
        'ch_many_2.png',
        'ch_many_3.png',
        'ch_many_4.png',
        'ch_many_5.png',
        'ch_single_1.png',
    ]
    for image_name in image_names:
        test_one(image_name)


if __name__ == '__main__':
    test_one('crop1.png')
    # test_many()
