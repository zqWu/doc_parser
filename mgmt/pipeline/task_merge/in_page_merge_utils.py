from typing import List

from file_group.data_model import PageInfo, InPagePartialSemanticBlock


def in_page_merge(pages: List[PageInfo], ignore_labels: List[str]) -> List[InPagePartialSemanticBlock]:
    """返回结果已经按照 page_num 排序"""
    result = []
    if pages:
        sorted_page: List[PageInfo] = sorted(pages, key=lambda p: p.page_num)
        for page in sorted_page:
            page_semantic_block: List[InPagePartialSemanticBlock] = _in_page_merge_one_page(page, ignore_labels)
            if page_semantic_block:
                result.extend(page_semantic_block)
    return result


def _in_page_merge_one_page(page: PageInfo, ignore_labels: List[str]) -> List[InPagePartialSemanticBlock]:
    page_num = page.page_num
    blocks = []

    if not page.elements:
        return blocks

    major_ele = []
    child_ele = []
    for ele in page.elements:
        if ele.ignore:
            continue

        if ele.label in ignore_labels:
            continue

        if ele.parent_id:
            child_ele.append(ele)
        else:
            major_ele.append(ele)
    #
    for idx, ele in enumerate(major_ele):
        major_id = ele.id
        children = [e for e in child_ele if e.parent_id == major_id]
        children.sort(key=lambda e: e.seq)
        child_ele_id = [e.id for e in children]
        if len(child_ele_id) == 0:
            child_ele_id = None
        block = InPagePartialSemanticBlock(page_num=page_num,
                                           label=ele.label,
                                           ele_id=ele.id,
                                           child_ele_id=child_ele_id,
                                           )
        blocks.append(block)
    #
    return blocks
