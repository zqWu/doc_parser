import cv2

from file_group.data_model import PageInfo


class PageElementViewer:
    """展示 PageElement"""
    # 文本
    font_color = (0, 0, 255)
    font_scale = 0.7
    font_thick = 2
    font = cv2.FONT_HERSHEY_SIMPLEX
    # bbox
    bbox_color = (0, 0, 255)
    bbox_thick = 1
    # 分割线
    split_line_color = (255, 0, 0)
    split_line_thick = 3
    # 统计
    static_color = (0, 255, 0)
    static_alpha = 0.4

    def __init__(self, img, page_info: PageInfo):
        self.img = img
        self.page_info = page_info

    def __call__(self, *args, **kwargs):
        if self.page_info is None:
            return

        for ele in self.page_info.elements:
            self.cv2_draw_bbox_and_text(ele.bbox, text=f'{ele.seq}_{ele.label}')

    def cv2_draw_bbox_and_text(self, bbox, text):
        # bbox
        left_top = (bbox[0], bbox[1])
        right_bottom = (bbox[2], bbox[3])
        cv2.rectangle(self.img, left_top, right_bottom, self.bbox_color, self.bbox_thick)
        # seq_label
        (w, h), _ = cv2.getTextSize(text, self.font, self.font_scale, self.font_thick)
        left, top = left_top
        cv2.putText(self.img,
                    text,
                    (left + 1, top + h + 1),
                    self.font,
                    self.font_scale,
                    self.font_color,
                    self.font_thick)
