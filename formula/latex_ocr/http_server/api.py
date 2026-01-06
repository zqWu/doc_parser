from PIL import Image
from pix2tex.cli import LatexOCR

# 公式识别
def formula_recogniztion(img: str):
    img_pil = Image.open(img)
    model = LatexOCR()
    pred = model(img_pil)
    return pred