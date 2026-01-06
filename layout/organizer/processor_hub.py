import torch

from detectron2.structures import Instances
from .bbox_selector import (
    NonOverlapSelector,
    DocLayNetScoredSelector,
    BboxCoordinateAlign,
    AdjustTextBbox,
    AdjustListItemScore,
    AdjustPictureBbox,
    RemoveElementInTable,
)
from .data_models import LayoutElement, PageElement
from .doclaynet_config import doclaynet_labels
from .layout_generator import (
    LayoutGeneratorInit,
    HeaderFooterProcessor,
    SpatialLayoutTreeGenerator,
    MergeCaption, AssignBboxSeq,
)


def tensor_to_numpy(_tensor: torch.Tensor):
    if _tensor.requires_grad:
        _tensor = _tensor.detach()

    if _tensor.get_device() >= 0:
        # cuda:0 =>0, cuda:3 =>3
        return _tensor.cpu().numpy()
    else:
        # use cpu, get_device=-1
        return _tensor.numpy()


def _instances_to_page_elements(instances: Instances, labels, cv2_img) -> PageElement:
    scores = tensor_to_numpy(instances.scores)
    pred_boxes = tensor_to_numpy(instances.pred_boxes.tensor)
    pred_classes = tensor_to_numpy(instances.pred_classes)
    raw_input = []
    for idx, bbox in enumerate(pred_boxes):
        label_id = int(pred_classes[idx])
        label = labels[label_id]
        score = float(scores[idx])
        element = LayoutElement(bbox, label, label_id, score, [])
        raw_input.append(element)
    pe = PageElement(labels, raw_input)
    pe.page_cv2_img = cv2_img
    return pe


def get_labels(label_type):
    if label_type == "doclaynet":
        return doclaynet_labels
    else:
        raise f"TODO label_type={label_type}"


def process_instances(label_type, instances: Instances, cv2_img):
    if label_type == "doclaynet":
        # pe: PageElement = _instances_to_page_elements(instances, doclaynet_labels, page_meta, cv2_img)
        pe: PageElement = _instances_to_page_elements(instances, doclaynet_labels, cv2_img)
        processors = [
            #  调整阶段
            BboxCoordinateAlign(),

            # stage: select bbox, 以下应当在一个类中进行处理
            NonOverlapSelector(),  # 没有冲突的

            # 当一个区域有多个 bbox时候的冲突调整
            AdjustListItemScore(),

            # DropLowCredential(0.1),
            # DebugDropLabel("Table"),  # debug

            # ###########  bbox筛选阶段
            NonOverlapSelector(),
            # DebugSelectorNoProcess(),
            DocLayNetScoredSelector(),
            RemoveElementInTable(),

            # ############ 布局处理阶段: 分析 bbox的顺序
            LayoutGeneratorInit(),
            HeaderFooterProcessor(),
            SpatialLayoutTreeGenerator(),
            MergeCaption(),
            AssignBboxSeq(),  # 布局处理后, 进行seq分配, 之后layout不允许改变

            # ########### 后处理阶段
            AdjustTextBbox(),
            AdjustPictureBbox(),
        ]
        for processor in processors:
            processor.pre_processor(pe)
            processor.process(pe)
            processor.post_processor(pe)

        return pe

    raise f"TODO label_type={label_type}"
