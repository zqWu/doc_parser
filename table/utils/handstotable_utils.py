from dataclasses import dataclass
from typing import List, Optional

from data_model import TableCell

""" 各种数据 <====> handsontable (简称hot) 数据结构"""


@dataclass
class HandsontableData:
    allCells: List[List[Optional[str]]]
    allCellsInfo: List[dict]
    mergedCells: List[dict]


def table_cell_to_hot_data(table_cells: List[TableCell]) -> dict:
    """转换到 handsontable 数据结构"""
    row_data: List = []
    merge_cells: List = []

    max_row_idx, max_col_idx = 0, 0
    for tc in table_cells:
        max_row_idx = max(max_row_idx, tc.row_start + tc.rowspan - 1)
        max_col_idx = max(max_col_idx, tc.col_start + tc.colspan - 1)

    for i in range(max_row_idx + 1):
        row_i_blank = []
        row_data.append(row_i_blank)
        for j in range(max_col_idx + 1):
            row_i_blank.append('')

    for tc in table_cells:
        row_start, col_start = tc.row_start, tc.col_start

        if tc.rowspan > 1 or tc.colspan > 1:
            # this is a span
            merge_cells.append({
                'row': row_start,
                'col': col_start,
                'rowspan': tc.rowspan,
                'colspan': tc.colspan}
            )

        for i in range(tc.rowspan):
            for j in range(tc.colspan):
                row_data[row_start + i][col_start + j] = tc.text

    return {'data': row_data, 'mergeCells': merge_cells}


def _prepare_hidden_map(hot_data: HandsontableData):
    max_row_idx, max_col_idx = 0, 0
    for cell in hot_data.allCellsInfo:
        rowspan = cell["rowspan"] if "rowspan" in cell.keys() else 1
        colspan = cell["colspan"] if "colspan" in cell.keys() else 1
        max_row_idx = max(max_row_idx, cell['row'] + rowspan - 1)
        max_col_idx = max(max_col_idx, cell['col'] + colspan - 1)

    hidden_map = []
    for i in range(max_row_idx + 1):
        row_i = []
        hidden_map.append(row_i)
        for j in range(max_col_idx + 1):
            row_i.append(0)

    for cell in hot_data.mergedCells:
        row = cell['row']
        col = cell['col']
        rowspan = cell["rowspan"] if "rowspan" in cell.keys() else 1
        colspan = cell["colspan"] if "colspan" in cell.keys() else 1
        for i in range(row, row + rowspan):
            for j in range(col, col + colspan):
                hidden_map[i][j] = 1
        hidden_map[row][col] = 0
    return hidden_map


def hot_data_2_table_cell(hot_data: HandsontableData) -> List[TableCell]:
    """hot dat => html cell"""

    def _get_text(_row, _col):
        return hot_data.allCells[_row][_col]

    hidden_map = _prepare_hidden_map(hot_data)

    table_cells: List[TableCell] = []
    for cell in hot_data.allCellsInfo:
        row = cell['row']
        col = cell['col']
        if hidden_map[row][col] == 1:
            continue

        text = _get_text(row, col)
        max_rowspan = cell["rowspan"] if "rowspan" in cell.keys() else 1
        max_colspan = cell["colspan"] if "colspan" in cell.keys() else 1

        rowspan = max_row_span(hidden_map, max_rowspan, col, row)
        colspan = max_col_span(hidden_map, max_colspan, col, row)

        if max_rowspan != rowspan:
            max_row_span(hidden_map, max_rowspan, col, row)
        if max_colspan != colspan:
            max_col_span(hidden_map, max_colspan, col, row)

        tc: TableCell = TableCell(text, None, row, col, rowspan, colspan)
        table_cells.append(tc)

    return table_cells


def max_col_span(hidden_map, max_colspan, col, row):
    col_len = len(hidden_map[0])
    max_length = min(col_len, col + max_colspan)  # exclude

    check_step = 0
    next_idx = col + check_step + 1

    while next_idx < max_length:
        if hidden_map[row][next_idx] == 1:
            check_step += 1
            next_idx = col + check_step + 1
        else:
            break
    return check_step + 1


def max_row_span(hidden_map, max_rowspan, col, row):
    row_len = len(hidden_map)
    max_length = min(row_len, row + max_rowspan)  # exclude

    check_step = 0
    next_idx = row + check_step + 1

    while next_idx < max_length:
        if hidden_map[next_idx][col] == 1:
            check_step += 1
            next_idx = row + check_step + 1
        else:
            break
    return check_step + 1
