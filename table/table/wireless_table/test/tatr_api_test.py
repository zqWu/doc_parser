import cv2

from wireless_table.tatr_reference import parse_table_structure


def test_parse_table_structure():
    img_path = 'image_src/img_1.png'
    img = cv2.imread(img_path)
    objects = parse_table_structure(img)
    for obj in objects:
        print(obj)


if __name__ == '__main__':
    test_parse_table_structure()
