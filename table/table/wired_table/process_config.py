# 这里放置一些重要的参数


# 最小的有效 bbox大小
bbox_min_h = 16
bbox_min_w = 16

# 2个bbox 轻微重叠判定: <= 此值
slight_overlap_threshold = 3

# 边界扫描步长
border_scan_step = min(bbox_min_w, bbox_min_h) // 2

"""在长/宽这个区域内的点, 默认是同一个表格 的 格点. 这个值应该与 最小表格 相当 min_h/2, min_w/2"""
vertex_adj_row_column_tolerance = min(bbox_min_w, bbox_min_h) // 2

# 以下是多边形 => bbox的配置参数
bbox_init_score = 1.0  # bbox 默认分值
factor_not_4_point = 0.2  # 非4边型bbox
factor_not_rect = 0.5  # 非矩形bbox
vertex_align_tolerance = 2  # 多边形顶点是否是顶点判定. |x-顶点| 超过此值认为远离顶点

bbox_inside_adj_tolerance = 3  # 判定2个矩形包含, 且一边重合的tolerance

bbox_area_over_table_area_threshold = 0.5  # bbox面积和/s(table) 至少达到这个才认为合理

boarder_align_tolerance = 5  # 当一个bbox足够靠近边缘时, 向边缘拓展
