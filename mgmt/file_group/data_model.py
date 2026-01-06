import json
from dataclasses import dataclass, asdict
from enum import Enum
from typing import List, Optional, Union


def asdict_ignore_none_value(dataclass_obj):
    return asdict(dataclass_obj, dict_factory=lambda x: {k: v for (k, v) in x if v is not None})


def dataclass_to_str(obj_dataclass):
    """ dataclass 对象 => str """
    return json.dumps(asdict_ignore_none_value(obj_dataclass), ensure_ascii=False)


def dataclass_list_to_str(obj_list):
    """ [dataclass] => str """
    return json.dumps([asdict_ignore_none_value(obj) for obj in obj_list], ensure_ascii=False)


class ProcessStatus(str, Enum):
    """处理状态"""
    wait: str = 'wait'
    in_progress: str = 'in_progress'
    success: str = 'success'
    fail: str = 'fail'


class PipelineStage(str, Enum):
    """流水线阶段"""
    split_page: str = 'split_doc_to_page'
    page_parse: str = 'parse_each_page'
    combine: str = 'combine_page_to_json'


class LogType(str, Enum):
    """ 日志类型 """
    task_type: str = 'task'  # 该日志描述 task 级别
    page_type: str = 'page'  # 该日志描述 page 级别.


@dataclass
class TaskLog:
    """流水线中的 task 执行日志"""
    start_t: str
    end_t: str
    task_name: str
    log_type: LogType
    page_num: Optional[int] = None
    success: bool = True
    err_msg: Optional[str] = None

    @staticmethod
    def deserialize_from_str_or_dict(str_or_dict) -> 'TaskLog':
        if not isinstance(str_or_dict, dict):
            the_dict = json.loads(str_or_dict)
        else:
            the_dict = str_or_dict
        return TaskLog(**the_dict)


@dataclass
class PipelineLog:
    """流水线日志 = 分隔符 + (0~N)条 task日志"""
    delimiter: str
    lines: List[TaskLog]

    @staticmethod
    def deserialize_from_str_or_dict(str_or_dict) -> 'PipelineLog':
        if not isinstance(str_or_dict, dict):
            the_dict = json.loads(str_or_dict)
        else:
            the_dict = str_or_dict
        return PipelineLog(**the_dict)


@dataclass
class CrossPage:
    page_num: int
    id: str

    @staticmethod
    def deserialize_from_str_or_dict(str_or_dict) -> 'CrossPage':
        if not isinstance(str_or_dict, dict):
            the_dict = json.loads(str_or_dict)
        else:
            the_dict = str_or_dict
        return CrossPage(**the_dict)


@dataclass
class MergeCell:
    col: int
    colspan: int
    row: int
    rowspan: int

    @staticmethod
    def deserialize_from_str_or_dict(str_or_dict) -> 'MergeCell':
        if not isinstance(str_or_dict, dict):
            the_dict = json.loads(str_or_dict)
        else:
            the_dict = str_or_dict
        return MergeCell(**the_dict)


@dataclass
class TableContent:
    data: List[List[Optional[str]]]
    mergeCells: List[MergeCell]

    @staticmethod
    def deserialize_from_str_or_dict(str_or_dict) -> 'TableContent':
        if not isinstance(str_or_dict, dict):
            the_dict = json.loads(str_or_dict)
        else:
            the_dict = str_or_dict

        # the_dict['mergeCells']
        if 'mergeCells' in the_dict:
            x = []
            if the_dict['mergeCells']:
                for e in the_dict['mergeCells']:
                    merge_cell: MergeCell = MergeCell.deserialize_from_str_or_dict(e)
                    x.append(merge_cell)
                the_dict['mergeCells'] = x

        return TableContent(**the_dict)


@dataclass
class BboxElement:
    """每个页面中对 bbox及其内容等描述"""
    bbox: List[Union[int, float]]  # 矩形框 left,top, right, bottom
    label: str  # 标签
    score: str  # 置信度
    seq: int  # 页面内序号
    id: str  # 唯一id
    parent_id: Optional[str] = None  # 该ele从属于哪一个 element
    content: Optional[Union[str, TableContent]] = None  # bbox的内容, str or TableContent
    ignore: Optional[bool] = False  # 是否标记忽略此元素
    cross_page: Optional[CrossPage] = None  # 是否跨页. 如表格分页了, 文本分页
    page_num: int = None  # 该bbox 所在的页码
    image_url: Optional[str] = None  # 该bbox的图片, 对于 label=table/figure/formula 需要原图
    text_height: Optional[float] = None  # 文本类, 字体高度, px

    @staticmethod
    def deserialize_from_str_or_dict(str_or_dict) -> 'BboxElement':
        if not isinstance(str_or_dict, dict):
            the_dict = json.loads(str_or_dict)
        else:
            the_dict = str_or_dict

        # cross_page
        if 'cross_page' in the_dict and the_dict['cross_page']:
            the_dict['cross_page'] = CrossPage.deserialize_from_str_or_dict(the_dict['cross_page'])

        # content
        if 'content' in the_dict and the_dict['content']:
            if the_dict['label'] == 'Table':
                the_dict['content'] = TableContent.deserialize_from_str_or_dict(the_dict['content'])

        return BboxElement(**the_dict)


@dataclass
class PageInfo:
    """代表文档中的每一页, 包含 源信息 和 解析结果"""
    # 源信息
    doc_id: str
    page_num: int  # 页码从 1 开始
    img_width: int  # 图片 width
    img_height: int  # 图片 height
    created_at: str
    updated_at: str
    url: Optional[str] = None  # 图片保存位置信息, 本地位置/远程访问位置
    elements: List[BboxElement] = None
    page_analysis: Optional[dict] = None  # 页面分析, 有助于后续处理

    def serialize_to_str(self):
        return dataclass_to_str(self)

    @staticmethod
    def deserialize_from_str_or_dict(str_or_dict) -> 'PageInfo':
        if not isinstance(str_or_dict, dict):
            the_dict = json.loads(str_or_dict)
        else:
            the_dict = str_or_dict
        if 'elements' in the_dict:
            x = []
            if the_dict['elements']:
                for e in the_dict['elements']:
                    bbox_ele: BboxElement = BboxElement.deserialize_from_str_or_dict(e)
                    x.append(bbox_ele)
                the_dict['elements'] = x
        return PageInfo(**the_dict)


@dataclass
class FileGroupMeta:
    doc_id: str
    source_doc_name: str  # 原始文件名, 只允许一个原始文件
    created_at: str
    updated_at: str
    #
    process_status: ProcessStatus  # 处理结果状态
    total_pages_num: int  # 总页数, 对于图片类只有1页
    #
    md_ready_at: Optional[str] = None  # markdown 就绪时间, 此值存在表示有markdown
    ext_id: Optional[str] = None  # 外部系统 记录的id
    err_msg: Optional[str] = None  # 最后一次错误信息

    @staticmethod
    def deserialize_from_str_or_dict(str_or_dict) -> 'FileGroupMeta':
        if not isinstance(str_or_dict, dict):
            the_dict = json.loads(str_or_dict)
        else:
            the_dict = str_or_dict
        return FileGroupMeta(**the_dict)


@dataclass
class InPagePartialSemanticBlock:
    """同一个页面内的, 不完整的 SemanticBlock"""
    page_num: int
    label: str  # 主element label
    ele_id: str  # 主 element_id
    child_ele_id: Optional[List[str]] = None  # 关联的child

    @staticmethod
    def deserialize_from_str_or_dict(str_or_dict) -> 'InPagePartialSemanticBlock':
        if not isinstance(str_or_dict, dict):
            the_dict = json.loads(str_or_dict)
        else:
            the_dict = str_or_dict
        return InPagePartialSemanticBlock(**the_dict)


@dataclass
class SemanticBlock:
    """ 可跨页的 semantic block. 语义不可分割"""
    id: str
    label: str
    nodes: List[InPagePartialSemanticBlock]
    trace_info: dict = None  # 来源
    extra_info: Optional[dict] = None

    @staticmethod
    def deserialize_from_str_or_dict(str_or_dict) -> 'SemanticBlock':
        if not isinstance(str_or_dict, dict):
            the_dict = json.loads(str_or_dict)
        else:
            the_dict = str_or_dict
        if 'nodes' in the_dict:
            x = []
            if the_dict['nodes']:
                for e in the_dict['nodes']:
                    _item = InPagePartialSemanticBlock.deserialize_from_str_or_dict(e)
                    x.append(_item)
                the_dict['nodes'] = x

        return SemanticBlock(**the_dict)


class OutlineType(str, Enum):
    """ 大纲类型 """
    chapter: str = '章'
    section: str = '小节'
    appendix: str = '附录'
    other: str = '其他'

    @staticmethod
    def from_str(str_value: str) -> Optional['OutlineType']:
        for member in OutlineType:
            if member.value == str_value:
                return member
        return None


@dataclass
class OutlineInfo:
    outline_type: OutlineType  # 章/节
    outline_seq: Union[str, int]  # 章节序号, 如 第一章=>1, 4.5.6节=>4.5.6节
    outline_name: str  # 章节内容
    # trace: 该 outline 从何而来
    trace_page_num: int
    trace_element_id: str
    trace_element_seq: int
    trace_source_content: str  # trace: 该 outline 从何而来

    @staticmethod
    def deserialize_from_str_or_dict(str_or_dict) -> 'OutlineInfo':
        if not isinstance(str_or_dict, dict):
            the_dict = json.loads(str_or_dict)
        else:
            the_dict = str_or_dict
        return OutlineInfo(**the_dict)
