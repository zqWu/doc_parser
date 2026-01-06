from abc import ABC
from typing import List

from .bbox_selector import PageElement
from .data_models import LayoutElement
from .doclaynet_config import bbox_priority_parameters, LinearLabelScore


class BaseElementScorer(ABC):
    pes: PageElement

    def __init__(self, pes: PageElement):
        self.pes = pes

    def score(self, element: LayoutElement) -> float:
        """ 对 element进行评分 """
        raise NotImplementedError


class WeightAndBiasElementScorer(BaseElementScorer):
    def __init__(self, pe, label_wb: List[LinearLabelScore]):
        super().__init__(pe)
        self.label_wb = {}
        for e in label_wb:
            self.label_wb[e.label] = e

    def score(self, element: LayoutElement) -> float:
        label = element.label
        param = self.label_wb[label]
        return param.weight * element.score + param.bias


class DocLayNetElementScorer(WeightAndBiasElementScorer):
    def __init__(self, pe):
        super().__init__(pe, bbox_priority_parameters)
