"""
这里负责将 BboxElement 转换成 markdown
所有 __pattern__ 只需要管 leading 换行, 无需考虑 tail 换行
"""
from typing import Optional, List

from file_group.data_model import BboxElement, TableContent
from pipeline.data_model import BboxLabel


def translate_2_txt(ele: BboxElement, has_style=True) -> Optional[str]:
    """
    把每个 element 处理成 text
    :param ele: BboxElement
    :param has_style: 是否有格式, True时自动处理格式, 如换行
    :return:
    """
    if ele is None:
        return None

    # 根据 label 路由到各个处理器
    if ele.label == BboxLabel.Caption.value:
        return _common_text_process(ele, has_style)

    if ele.label == BboxLabel.Footnote.value:
        return _common_text_process(ele, has_style)

    if ele.label == BboxLabel.Formula.value:
        return _formula_process(ele, has_style)

    if ele.label == BboxLabel.ListItem.value:
        return _common_text_process(ele, has_style)

    if ele.label == BboxLabel.PageFooter.value:
        return _common_text_process(ele, has_style)

    if ele.label == BboxLabel.PageHeader.value:
        return _common_text_process(ele, has_style)

    if ele.label == BboxLabel.Picture.value:
        return _picture_process(ele, has_style)

    if ele.label == BboxLabel.SectionHeader.value:
        return _common_text_process(ele, has_style)

    if ele.label == BboxLabel.Table.value:
        # return _table_process(ele, has_style)
        return _table_process_md(ele, has_style)

    if ele.label == BboxLabel.Text.value:
        return _common_text_process(ele, has_style)

    if ele.label == BboxLabel.Title.value:
        return _common_text_process(ele, has_style)
    raise ValueError(f'不识别的label={ele.label}')


def _remove_leading_new_line(the_str: str):
    leading_new_line_num = 0
    for i in range(len(the_str)):
        if the_str[i] != '\n':
            leading_new_line_num += 1
            break
    return the_str[leading_new_line_num:]


def _table_process_csv(ele: BboxElement, has_style=True) -> str:
    def _row_text_escape(row_txt: List[str]):
        """换行转换 \n => <br/>, 这样能够渲染 """
        return [e.replace('\n', '<br/>') for e in row_txt]

    table_rows: List[List[Optional[str]]] = ele.content.data
    table_csv = ''
    for a_row in table_rows:
        if None in a_row:
            raise ValueError(f'不应该包含 None, {ele.page_num}')
        a_row = _row_text_escape(a_row)
        row_csv = ','.join(a_row)
        table_csv += row_csv + '\n'
    table_csv = table_csv[:-1]
    return table_csv


def _table_process_md(ele: BboxElement, has_style=True) -> str:
    _pattern_ = """__text1__"""

    def _row_text_escape(row_txt: List[str]):
        """换行转换 \n => <br/>, 这样能够渲染 """
        return [e.replace('\n', '<br/>') for e in row_txt]

    def _row_text_to_md_format(row_txt: List[str]):
        """ 使用 md格式将一行文本连起来 """
        return '|' + '|'.join(row_txt) + '|\n'

    all_md = ''
    if ele.content and (isinstance(ele.content, TableContent)):
        rows: List[List[str]] = ele.content.data
        for row_idx in range(len(rows)):
            row_i_data: List[str] = rows[row_idx]
            row_i_data: List[str] = _row_text_escape(row_i_data)
            all_md += _row_text_to_md_format(row_i_data)
            if row_idx == 0:
                all_md += _row_text_to_md_format(['--' for _ in row_i_data])

    result = _pattern_.replace('__text1__', all_md)
    if has_style:
        result = _remove_leading_new_line(result)
    return result


def _picture_process(ele: BboxElement, has_style=True) -> str:
    _pattern_ = """![图片地址](__text__)"""  # markdown 图片
    result = _pattern_
    if ele.image_url:
        result = result.replace('__text__', ele.image_url)
    if has_style:
        result = _remove_leading_new_line(result)
    return result


def _formula_process(ele: BboxElement, has_style=True) -> str:
    _pattern_ = """
$$
__text1__
$$
![图片地址](__text2__)"""
    result = _pattern_.replace('__text1__', ele.content or '')
    if ele.image_url:
        result = result.replace('__text2__', ele.image_url)
    if has_style:
        result = _remove_leading_new_line(result)
    return result


def _common_text_process(ele: BboxElement, has_style=True) -> str:
    _pattern_ = """__text__"""
    result = _pattern_.replace('__text__', ele.content or '')
    if has_style:
        result = _remove_leading_new_line(result)
    return result
