import xml.etree.ElementTree as ET
from typing import List

from data_model import TableCell


def table_cell_to_html(table_cells: List[TableCell]) -> str:
    max_row = max(table_cells, key=lambda e: e.row_start)
    # border="1" style="white-space:pre" 这样预览的时候, 回车换行会得到保留
    html_table = ET.Element('table', attrib={'border': '1', 'style': 'white-space:pre'})

    for i in range(max_row.row_start + 1):
        cell_of_row_i = [e for e in table_cells if e.row_start == i]
        html_tr = ET.SubElement(html_table, 'tr')
        cell_of_row_i.sort(key=lambda e: e.col_start)
        for col in cell_of_row_i:
            attrib = {}
            if col.rowspan > 1:
                attrib['rowspan'] = str(col.rowspan)
            if col.colspan > 1:
                attrib['colspan'] = str(col.colspan)
            html_td = ET.SubElement(html_tr, 'td', attrib)
            html_td.text = col.text if col.text is not None else ''

    return str(ET.tostring(html_table, encoding="unicode", short_empty_elements=False))


def _unmerge_table_cell(table_cells: List[TableCell]):
    """
    将所有合并的单元格进行拆分 colspan
    :param table_cells:
    :return: (拆分的 cell, max_row_idx, max_col_idx)
    """
    unmerged_cells: List[TableCell] = []
    max_row_idx = 0
    max_col_idx = 0
    for tc in table_cells:
        for i in range(tc.rowspan):
            row = tc.row_start + i
            max_row_idx = max(max_row_idx, row)
            for j in range(tc.colspan):
                col = tc.col_start + j
                max_col_idx = max(max_col_idx, col)
                unmerged_cells.append(TableCell(tc.text, None, row, col, 1, 1))
    return unmerged_cells, max_row_idx, max_col_idx


def _row_text_to_md_format(row_txt: List[str]):
    return '|' + '|'.join(row_txt) + '|\n'


def table_cell_to_md(table_cells: List[TableCell]):
    """markdown格式输出, 把所有的merge cell全部展开
    有问题: 当单元格内文本包含换行符时, 影响md的格式
    """
    unmerged_cells, max_row_idx, max_col_idx = _unmerge_table_cell(table_cells)
    all_md = ''
    for row_idx in range(max_row_idx + 1):
        row_of_i = [e for e in unmerged_cells if e.row_start == row_idx]
        row_of_i.sort(key=lambda e: e.col_start)

        all_md += _row_text_to_md_format([t.text for t in row_of_i])
        if row_idx == 0:
            all_md += _row_text_to_md_format(['--' for _ in row_of_i])
    return all_md


def table_cell_to_csv(table_cells: List[TableCell]):
    """csv格式输出, 把所有的merge cell全部展开"""
    raise 'TODO'
