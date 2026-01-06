"""
图片 parse成文本的 task

顺序不能乱:

split_page: 把 pdf 切成一页页的图片
layout: 对每一页图片进行 layout分析
parse_content: 对layout后的子结构, 进行分析
"""
