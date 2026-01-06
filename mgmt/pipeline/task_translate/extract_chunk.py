from dataclasses import dataclass
from typing import List, Optional

from file_group.data_model import SemanticBlock, BboxElement
from file_group.file_group import FileGroup
from logger import get_logger
from pipeline.data_model import BboxLabel
from pipeline.task_translate.translator_txt import translate_2_txt

logger = get_logger(__name__)

_label_map = {
    BboxLabel.Caption.value: 'text',
    BboxLabel.Footnote.value: 'text',
    BboxLabel.Formula.value: 'formula',
    BboxLabel.ListItem.value: 'text',
    BboxLabel.PageFooter.value: 'text',
    BboxLabel.PageHeader.value: 'text',
    BboxLabel.Picture.value: 'Picture',
    BboxLabel.SectionHeader.value: 'text',
    BboxLabel.Table.value: 'table',
    BboxLabel.Text.value: 'text',
    BboxLabel.Title.value: 'text',
}


@dataclass
class Chunk:
    content: str
    label: str
    extra: Optional[dict] = None


class TaskTranslateChunk:
    """
    得到所有 Chunk [临时] .
    不允许对 file_group 进行任何修改
    """

    def __init__(self, file_group: FileGroup):
        self.file_group = file_group

    def prepare_chunks(self) -> (str, List[Chunk]):
        semantic_blocks: List[SemanticBlock] = self.file_group.get_semantic_block()
        chunks: List[Chunk] = []
        for sb in semantic_blocks:
            err_msg, a_chunk = self._process_one_semantic_block(sb)
            if err_msg:
                return err_msg, None
            elif a_chunk:
                chunks.append(a_chunk)
        return None, chunks

    def _process_one_semantic_block(self, sb: SemanticBlock) -> (str, Chunk):
        """
        semantic_block的结构是
        major_1---[ child_x ] (几何结构上更接近)
        major_2---[ child_y ]
        major_3---[ child_z ]

        解析成文本,顺序如下, major放在一起, child放一起

        [child_x_txt] <=== 主要说明
        [child_y_txt] <=== 次要说明
        [child_z_txt] <=== 次要说明

        major_1_txt
        major_2_txt
        major_3_txt

        :param sb:
        :return:
        """
        result = ''
        all_ele: List[BboxElement] = self._reorder_semantic_bbox_for_translate(sb)
        urls = []
        for e in all_ele:
            if e.image_url:
                urls.append(e.image_url)
            ele_text = translate_2_txt(e, has_style=False)  # translate_2_md
            if ele_text:
                result += ele_text
            else:
                logger.warning(f'{e} => None')

        a_chunk = Chunk(content=result, label=_label_map.get(sb.label))
        if urls:
            if not a_chunk.extra:
                a_chunk.extra = {}
            a_chunk.extra['urls'] = urls
        return None, a_chunk

    def _reorder_semantic_bbox_for_translate(self, sb: SemanticBlock) -> List[BboxElement]:
        """
        semantic_block的结构是
        major_1---[ child_x ] (几何结构上更接近)
        major_2---[ child_y ]
        major_3---[ child_z ]

        解析成文本,顺序如下, major放在一起, child放一起
        [child_x_txt] <=== 主要说明
        [child_y_txt] <=== 次要说明
        [child_z_txt] <=== 次要说明
        major_1_txt
        major_2_txt
        major_3_txt
        """
        # 查找 bboxElement, 排序等待处理
        major_ele = []
        child_ele = []
        for node in sb.nodes:
            ele: BboxElement = self.file_group.find_bbox_element(node.page_num, node.ele_id)
            if not ele:
                raise ValueError(f'找不到 page={node.page_num}, ele_id={node.ele_id}')
            major_ele.append(ele)
            if node.child_ele_id:
                for ele_id in node.child_ele_id:
                    child_ele.append(self.file_group.find_bbox_element(node.page_num, ele_id))
        all_ele = child_ele
        all_ele.extend(major_ele)
        return all_ele
