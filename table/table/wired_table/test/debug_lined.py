from utils.debug_utils import (
    img_draw_grid,
    lined_img_add_polygon,
    img_add_bbox,
)

"""有线表格 debug"""
img_path = '../../../image_src/weird_254.png'

"""在图形上添加标尺"""
img_draw_grid(img_path)

color_green = (0, 255, 0)  # BGR
color_red = (0, 0, 255)  # BGR
color_blue = (255, 0, 0)  # BGR
color = color_red
"""直接绘制 模型的输出 polygons"""
lined_img_add_polygon(img_path, color=color)

""" 原图 + bbox"""
img_add_bbox(img_path, color=color)
