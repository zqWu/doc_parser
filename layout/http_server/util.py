from dataclasses import dataclass
from typing import List, Union, Optional

from organizer import process_instances
from organizer.data_models import PageElement, LayoutTree, TreeNode
from predictor import Predictor


@dataclass
class BboxElement:
    bbox: List[Union[int, float]]  # 矩形框 left,top, right, bottom
    label: str  # 标签
    score: str  # 置信度
    seq: int
    id: str
    parent_id: Optional[str]


def _preorder_process(node: TreeNode, collector: List[BboxElement]):
    """先序遍历处理 TreeNode"""
    if node is None:
        return None

    _preorder_process(node.left, collector)

    # 对当前node的处理
    ele = BboxElement(
        node.element.bbox,
        node.element.label,
        f'{node.element.score:.2f}',
        node.seq,
        node.id,
        node.parent_id
    )
    collector.append(ele)

    # 对当前node的处理: 结束
    _preorder_process(node.right, collector)


def predict_json(cv2_img, predictor: Predictor):
    height, width, _ = cv2_img.shape

    # 使用模型处理
    # 后处理 得到 layout tree
    instance = predictor(cv2_image=cv2_img)
    pe: PageElement = process_instances("doclaynet", instance, cv2_img)

    layout_tree: LayoutTree = pe.layout_tree

    # 处理成  接口数据
    all_nodes: List[TreeNode] = []
    if layout_tree.header:
        all_nodes.append(layout_tree.header)
    if layout_tree.footer:
        all_nodes.append(layout_tree.footer)
    for node in layout_tree.content:
        all_nodes.append(node)

    collector = []
    for node in all_nodes:
        _preorder_process(node, collector)

    result = {"img_width": width, "img_height": height, "elements": collector}
    return result
