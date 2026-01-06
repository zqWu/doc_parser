from typing import List, Optional, Union

from data_model import Bbox
from ext_api.ocr.api_ocr import OcrAPI, OcrRow
from utils.geo_utils import intersection_area, expand_bbox_to_adjacent, encompass_bbox_list

ocr_api = OcrAPI()

"""
读光 模型
https://www.modelscope.cn/models/damo/cv_dla34_table-structure-recognition_cycle-centernet/summary
存在的问题: 边界上的 bbox 不能被遗漏， 案例 07.png , 08.png
"""


def _get_omit_text(cv2_img, list_bbox: List[Bbox]) -> Optional[List[OcrRow]]:
    result: List[OcrRow] = ocr_api.det_and_extra(cv2_img)
    if (result is None) or (len(result) == 0):
        return None

    # 这些 rect 应该在 bbox中
    omitted_text_bbox: List[OcrRow] = []
    for ele in result:
        text_bbox = Bbox(ele.bbox[0], ele.bbox[1], ele.bbox[2], ele.bbox[3])
        found = None
        s_text_bbox = text_bbox.area()
        for target in list_bbox:
            dx, dy, ds = intersection_area(text_bbox, target)
            if ds / s_text_bbox > 0.9:
                found = target
                continue
        if found is None:
            omitted_text_bbox.append(ele)
            print(f'有忽略的文本 {ele.text}')

    return omitted_text_bbox


def _create_new_bbox(cv2_img, list_bbox: List[Bbox], omitted_text_bbox: List[OcrRow]):
    H, W, _ = cv2_img.shape

    encompass: Bbox = encompass_bbox_list(list_bbox)
    to_process = [Bbox(e.bbox[0], e.bbox[1], e.bbox[2], e.bbox[3]) for e in omitted_text_bbox]

    while len(to_process) > 0:
        target = to_process.pop(0)
        outer_border = Bbox(0, 0, W - 1, H - 1)
        # 在上下方
        if target.left >= encompass.left:
            outer_border.left = encompass.left
        if target.right <= encompass.right:
            outer_border.right = encompass.right
        if target.top >= encompass.top:
            outer_border.top = encompass.top
        if target.bottom <= encompass.bottom:
            outer_border.bottom = encompass.bottom

        inner_bbox = []
        inner_bbox.extend(list_bbox)
        inner_bbox.extend(to_process)
        expand_bbox_to_adjacent(target, list_bbox, outer_border, step=2)
        list_bbox.append(target)
        print(f'patch_omit_text add bbox {target}')


def patch_omit_text_bbox(cv2_img, list_bbox: List[Bbox]):
    omitted_text_bbox: Optional[List[OcrRow]] = _get_omit_text(cv2_img, list_bbox)
    if omitted_text_bbox is not None and len(omitted_text_bbox) > 0:
        _create_new_bbox(cv2_img, list_bbox, omitted_text_bbox)
