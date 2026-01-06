import cv2

from wired_table import parse_table_structure
from wired_table import polygons_to_non_overlap_bbox
from wired_table import patch_boundary_bbox


def test_patch_bbox_if_border_not_exist():
    image_path = 'image_src/img_13.png'
    cv2_img = cv2.imread(image_path)
    result = parse_table_structure(cv2_img)

    polygons = result['polygons']
    bbox_list = polygons_to_non_overlap_bbox(cv2_img, polygons)
    size0 = len(bbox_list)
    patch_boundary_bbox(bbox_list, border_scan_step=7)
    print(f'before patch size={size0}, after size={len(bbox_list)}')


if __name__ == '__main__':
    test_patch_bbox_if_border_not_exist()
