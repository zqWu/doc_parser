from typing import Optional, List

from file_group.data_model import MergeCell, TableContent

data = [
    ['储存方式', '最大净空\n高度h（m）', '最大储物高度', '喷水强度\n[L/（min·m²）]', '作用面积', '持续喷水\n时间（h）'],
    ['堆垛、托盘', '9.0', 'h≤3.5', '8.0', '160', '1.0'],
    [None, None, '3.5<h≤6.0', '10.0', '', '1. 5'],
    [None, None, '6.0<h≤7.5', '14.0', '200\n160', None],
    ['单、双、\n多排货架', None, 'h≤3.0', '6.0', None, None],
    [None, None, '3.0<h≤3.5', '8.0', None, None],
    ['单、双排货架', None, '3.5<h≤6.0', '18.0', None, None],
    [None, None, '6.0<h≤7.5', '14.0+1J', '200', None],
    ['多排货架', None, '3.5<h≤4.5', '12.0', None, None],
    [None, None, '4.5<h≤6.0', '18.0', None, None],
    [None, None, '6.0<h≤7.5', '18.0+1J', None, None]
]

mergeCells = [
    MergeCell(col=0, colspan=1, row=1, rowspan=3),
    MergeCell(col=0, colspan=1, row=6, rowspan=2),
    MergeCell(col=0, colspan=1, row=8, rowspan=3),
    MergeCell(col=4, colspan=1, row=3, rowspan=4),
    MergeCell(col=1, colspan=1, row=1, rowspan=10),
    MergeCell(col=0, colspan=1, row=4, rowspan=2),
    MergeCell(col=5, colspan=1, row=2, rowspan=9),
    MergeCell(col=4, colspan=1, row=7, rowspan=4)]

content: TableContent = TableContent(data=data, mergeCells=mergeCells)


def _process_table_content(content: TableContent):
    rows: List[List[Optional[str]]] = content.data
    merge_cells: List[MergeCell] = content.mergeCells
    # col row rowspan colspan
    for mc in merge_cells:
        cell_content: str = rows[mc.row][mc.col]
        for row_idx in range(mc.row, mc.row + mc.rowspan):
            for col_idx in range(mc.col, mc.col + mc.colspan):
                rows[row_idx][col_idx] = cell_content

    # 确认 rows 没有 null
    for a_row in rows:
        for idx in range(len(a_row)):
            if a_row[idx] is None:
                a_row[idx] = ''
                raise ValueError(f'处理错误: 不应当有None')


_process_table_content(content)
