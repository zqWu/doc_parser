from utils.debug_utils import (
    img_draw_grid,
    wireless_img_draw_rows,
    wireless_img_draw_column,
    wireless_img_draw_span
)

"""有线表格 debug"""
img_path = 'image_src/img_8.png'

"""在图形上添加标尺"""
img_draw_grid(img_path)

"""直接绘制 模型的输出 polygons"""
wireless_img_draw_rows(img_path)
wireless_img_draw_column(img_path)
wireless_img_draw_span(img_path)
