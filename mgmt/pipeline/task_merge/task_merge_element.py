import uuid
from typing import Optional, List

from file_group.data_model import (
    InPagePartialSemanticBlock,
    SemanticBlock,
    TableContent,
    BboxElement
)
from file_group.file_group import FileGroup
from logger import get_logger
from pipeline.data_model import BboxLabel
from pipeline.pipeline_task import PipelineTask
from pipeline.task_merge.in_page_merge_utils import in_page_merge
from pipeline.task_merge.llm_adapter_merge_v1 import LlmAdapterMergeV1

logger = get_logger(__name__)


class TaskMergeElement(PipelineTask):
    """同一个页面内的 BboxElement进行合并
    - 使用 【layout结构 & 大语言模型】进行 merge
    - 目前合并
        - merge list_item
        - merge table
        - merge text
    - 测试文档: 中华人民共和国船舶技术法规2020_page61.pdf 进行测试
    """
    ignore_labels = [
        BboxLabel.PageHeader.value,
        BboxLabel.PageFooter.value,
    ]

    fit_labels = [BboxLabel.ListItem.value,
                  BboxLabel.Table.value,
                  BboxLabel.Text.value
                  ]

    def __init__(self, file_group: FileGroup, **kwargs):
        super().__init__(file_group, **kwargs)
        self.llm_adapter = LlmAdapterMergeV1(**kwargs)

    def __call__(self, *args, **kwargs) -> Optional[str]:
        # in page merge
        pages = self.file_group.get_all_pages()
        logger.info('in page merge...')
        paged_block: List[InPagePartialSemanticBlock] = in_page_merge(pages, self.ignore_labels)

        # cross page merge
        logger.info('cross page merge...')
        self.merge_ele_cross_page(paged_block)
        return None

    def merge_ele_cross_page(self, paged_block: List[InPagePartialSemanticBlock]):
        result: List[SemanticBlock] = []
        temp_skip = []  # 记录在合并之前
        precede_nodes: List[InPagePartialSemanticBlock] = []  # 记录一次处理
        while len(paged_block) > 0:

            if len(precede_nodes) == 0:
                precede_nodes.append(paged_block.pop(0))

            next_node = None
            while len(paged_block) > 0:
                next_node = paged_block.pop(0)
                if next_node.label in self.ignore_labels:
                    temp_skip.append(next_node)
                else:
                    break
            if next_node is None:
                break
            if not self.check_if_can_merge(precede_nodes, next_node):
                # 未跨页
                # precede_node => SemanticBlock
                # next_node => precede_node
                if self.flag_debug:
                    page_nums = [n.page_num for n in precede_nodes]
                    if len(page_nums) > 1:
                        logger.debug(f'已关联 page=[{page_nums}]')
                semantic_block = self.semantic_factory(precede_nodes)
                result.append(semantic_block)
                precede_nodes = [next_node]
                # 处理 temp_skip, 这个必须在 此之后处理
                for ele in temp_skip:
                    semantic_block = self.semantic_factory([ele])
                    result.append(semantic_block)
                temp_skip = []
            else:
                precede_nodes.append(next_node)
                # 跨页 next_node 追加到 precede_node

        # save
        self.file_group.save_semantic_block(result)

    def semantic_factory(self, precede_nodes: List[InPagePartialSemanticBlock]) -> SemanticBlock:
        head: InPagePartialSemanticBlock = precede_nodes[0]
        head_ele: BboxElement = self.file_group.find_bbox_element(head.page_num, head.ele_id)
        return SemanticBlock(
            id=str(uuid.uuid4()).replace('-', '_'),
            label=head.label,
            nodes=precede_nodes,
            trace_info={
                'page_num': head.page_num,
                'bbox': ','.join([str(xy) for xy in head_ele.bbox]),
            },
        )

    def check_if_can_merge(self, precede_nodes, next_node):
        if next_node is None:
            return False

        precede_tail = precede_nodes[-1]
        is_cross_page = precede_tail.page_num != next_node.page_num
        is_same_label = is_cross_page and (precede_tail.label == next_node.label)
        is_label_fit = is_same_label and (precede_tail.label in self.fit_labels)
        is_can_merge = is_label_fit and (self.can_merge_same_label(precede_tail, next_node))
        return is_can_merge

    def can_merge_same_label(self,
                             precede_tail: InPagePartialSemanticBlock,
                             next_node: InPagePartialSemanticBlock):
        # 这里已经保证了 所有的 label 都是相同的
        ele1: BboxElement = self._get_major_element(precede_tail)
        ele2: BboxElement = self._get_major_element(next_node)
        #
        can_merge = self.try_merge_list_item(ele1, ele2)
        if can_merge:
            return True
        #
        can_merge = self.try_merge_table(ele1, ele2)
        if can_merge:
            return True
        #
        can_merge = self.try_merge_text(ele1, ele2)
        if can_merge:
            return True
        #
        return False

    def try_merge_list_item(self, ele1: BboxElement, ele2: BboxElement) -> bool:
        if ele1.label != BboxLabel.ListItem.value:
            return False
        return True

    def _get_major_element(self, node: InPagePartialSemanticBlock) -> BboxElement:
        page_info1 = self.file_group.get_page_info(node.page_num)
        major_ele = [e for e in page_info1.elements if e.id == node.ele_id]
        ele1: BboxElement = major_ele[0]
        return ele1

    def try_merge_text(self, ele1: BboxElement, ele2: BboxElement) -> bool:
        if ele1.label != BboxLabel.Text.value:
            return False

        if (not ele1.content) or (not ele2.content):
            if not ele1.content:
                logger.warning(f'text but content is None @ {ele1.page_num}')
            if not ele2.content:
                logger.warning(f'text but content is None @ {ele2.page_num}')
            return False

        kwargs = {
            'sentence_1': ele1.content,
            'sentence_1_page_num': ele1.page_num,
            'sentence_2': ele2.content,
        }
        err_msg, can_merge = self.llm_adapter(**kwargs)
        return can_merge

    def try_merge_table(self, ele1: BboxElement, ele2: BboxElement) -> bool:
        if ele1.label != BboxLabel.Table.value:
            return False

        def table_column_size(content: TableContent) -> int:
            """content结构 是 {data: 表格数据 [ [], [], ... ],"""
            if isinstance(content, TableContent):
                row0 = content.data[0]
                column_num = len(row0)
                return column_num
            else:
                raise ValueError('Bug: 数据结构不正确')

        # column_num 相等即认为是同一个表格: 比较粗暴
        if (not ele1.content) or (not ele2.content):
            return False
        column1 = table_column_size(ele1.content)
        return column1 != -1 and column1 == table_column_size(ele2.content)
