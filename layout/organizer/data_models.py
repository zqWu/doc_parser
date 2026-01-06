import uuid
from abc import ABC
from dataclasses import dataclass
from enum import Enum
from typing import List, Union, Optional

from logger import get_logger

logger = get_logger(__name__)


@dataclass
class LayoutElement:  # rename to BboxElement
    bbox: List[Union[int, float]]  # 矩形框 left,top, right, bottom
    label: str  # 标签
    label_id: int  # label对应的 id
    score: float  # 置信度
    extra_info: List  # 保留任何信息 ==> rename to process_log
    as_text: Optional[str]

    def __init__(self, bbox, label, label_id, score, extra_info=None):
        self.bbox = bbox
        self.label = label
        self.label_id = label_id
        self.score = score
        self.extra_info = extra_info
        self.as_text = None

    def __repr__(self):
        return f"label={self.label}, score={self.score},bbox={self.bbox}"


class TreeNodeType(str, Enum):
    header: str = "header"
    paragraph: str = "paragraph"
    table: str = "table"
    figure: str = "figure"
    list: str = "list"
    image: str = "image"
    caption: str = "caption"  # table/figure/image_names 可能包含 caption
    title1: str = "title1"
    title2: str = "title2"
    formula: str = "formula"
    footer: str = "footer"
    reference: str = "reference"


@dataclass
class TreeNode:
    """left -> self -> right"""
    node_type: TreeNodeType
    element: LayoutElement
    left: Optional["TreeNode"]
    right: Optional["TreeNode"]
    #
    id: str
    parent_id: Optional[str]
    seq: int

    def __init__(self, node_type: TreeNodeType, element: LayoutElement):
        self.node_type = node_type
        self.element = element
        self.left = None
        self.right = None
        #
        self.seq = -1
        self.id = str(uuid.uuid4())
        self.parent_id = None


@dataclass
class LayoutTree:
    header: Optional[TreeNode]
    content: Optional[List[TreeNode]]
    footer: Optional[TreeNode]

    def __init__(self):
        self.header = None
        self.content = []
        self.footer = None


@dataclass
class PageElement:
    page_cv2_img: None  # 整个页面对应的图片内容, cv2格式
    labels: List[str]  # 所有 label
    raw_input: List[LayoutElement]  # 所有 element
    ele_candidate: List[int]  # 待处理的 element, processor会不断处理这里的内容
    ele_keep: List[int]  # page中 需要保留的 element, processor中, 要保留的元素
    ele_drop: List[int]  # page中 drop的 element, processor中, 要丢弃的元素
    #
    layout_statistics: tuple  # 仅做记录 & 展示 x_min, y_min, x_grid, y_grid, x_max, y_max, x_stride, y_stride
    layout_grid_line: List  # 分割线 (start_point, end_point) = (x1, y1, x2, y2)
    layout_ele: List[int]  # 排版需要处理的 element
    layout_tree: LayoutTree  # 页面布局树

    def __init__(self, labels, ele_input, ele_candidate=None, ele_keep=None, ele_drop=None):
        self.labels = labels
        self.raw_input = ele_input
        self.page_cv2_img = None
        #
        self.layout_tree = LayoutTree()
        self.layout_ele = None
        self.layout_grid_line = []
        self.layout_statistics = None
        self.ele_keep = [] if ele_keep is None else ele_keep
        self.ele_drop = [] if ele_drop is None else ele_drop
        if ele_candidate is None:
            self.ele_candidate = list(range(len(ele_input)))
        else:
            self.ele_candidate = ele_candidate
        self.extra_info = []


class BaseProcessor(ABC):

    def __init__(self):
        pass

    def pre_processor(self, pe: PageElement):
        logger.debug(f"{self.__class__} process")
        pass

    def process(self, pe: PageElement) -> None:
        """select方法的结果, 直接体现在修改 elements """
        raise NotImplementedError

    def post_processor(self, pe: PageElement):
        pass

    @staticmethod
    def filter_element_by_label(pe: PageElement, label: Union[str, List[str]], idx_list: List[int]):
        """从 list中 筛选出 符合label约束的 idx"""
        if isinstance(label, str):
            return [idx for idx in idx_list if pe.raw_input[idx].label == label]
        if isinstance(label, List):
            return [idx for idx in idx_list if pe.raw_input[idx].label in label]

    @staticmethod
    def append_info(pe: PageElement, idx: int, info: str) -> None:
        pe.raw_input[idx].extra_info.append(info)

    @staticmethod
    def find_index_of_bbox(pe: PageElement, bbox):
        for idx, ele in enumerate(pe.raw_input):
            _bbox = ele.bbox
            if (
                    bbox[0] == _bbox[0] and
                    bbox[1] == _bbox[1] and
                    bbox[2] == _bbox[2] and
                    bbox[3] == _bbox[3]):
                return idx
        return None
