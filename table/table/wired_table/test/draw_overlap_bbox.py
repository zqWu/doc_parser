import cv2

from data_model import Bbox
from utils.cv2_utils import draw_bbox

rect1 = [2235.46, 119.32, 2238.57, 158.69]
rect2 = [2234.76, 154.47, 2238.66, 191.68]

bbox1 = Bbox.from_point(rect1)
bbox2 = Bbox.from_point(rect2)

img_path = 'image_src/15.png'
cv2_img = cv2.imread(img_path)
draw_bbox(cv2_img, bbox1, fill=1)
draw_bbox(cv2_img, bbox2, color=(255, 0, 0), fill=0)
cv2.imwrite('output/overlap.png', cv2_img)
