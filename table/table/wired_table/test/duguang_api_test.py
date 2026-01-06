import cv2

from wired_table import (
    parse_table_structure,
    polygons_to_non_overlap_bbox
)


def test_parse_table_structure():
    image_path = 'image_src/01.png'
    img = cv2.imread(image_path)
    result = parse_table_structure(img)
    print(result)


def test_polygons_to_non_overlap_bbox():
    image_path = 'image_src/07.png'
    cv2_img = cv2.imread(image_path)
    result = parse_table_structure(cv2_img)

    polygons = result['polygons']
    bbox_list = polygons_to_non_overlap_bbox(cv2_img, polygons)
    for i, bbox in enumerate(bbox_list):
        print(f'idx={i}, bbox={bbox}')
        assert bbox.right > bbox.left, 'bbox.right < bbox.left'
        assert bbox.bottom > bbox.top, 'bbox.bottom < bbox.top'


if __name__ == '__main__':
    # test_parse_table_structure()
    test_polygons_to_non_overlap_bbox()
