"""ocr 识别文本"""
import os
import sys

sys.path.append(os.path.dirname(os.path.realpath(__file__)))

from table_api import table_to_html, image_to_table_cell  # noqa: E402
