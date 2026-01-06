from dataclasses import dataclass
from typing import List, Optional

""""所有使用到的 data class"""


@dataclass
class Bbox:
    left: [int | float]
    top: [int | float]
    right: [int | float]
    bottom: [int | float]
    score: float = 1.0  # bbox 置信度

    @staticmethod
    def from_point(pts: List):
        assert 4 == len(pts), '必须是 4个数值, left,top,right,btm'
        return Bbox(pts[0], pts[1], pts[2], pts[3])

    def __repr__(self):
        return f'[{self.left:.2f}, {self.top:.2f}, {self.right:.2f}, {self.bottom:.2f}, score={self.score:.4f}]'

    def height(self):
        return self.bottom - self.top

    def width(self):
        return self.right - self.left

    def area(self):
        return (self.right - self.left) * (self.bottom - self.top)


@dataclass
class Cell:
    bbox: Bbox
    text: Optional[str]

    def __repr__(self):
        return f'[{self.bbox}, {self.text}]'


@dataclass
class ObjectInstance:
    label: str
    score: float
    bbox: Bbox

    def __repr__(self):
        return f'label={self.label}, score={self.score}, bbox={self.bbox}'


@dataclass
class RowColumn:
    """ row: y方向 起始-结束"""
    """ column: x方向 起始-结束"""
    start: [int | float]
    end: [int | float]

    def __repr__(self):
        return f'[{self.start}, {self.end}]'


@dataclass
class TableCell:
    text: str
    bbox: Optional[Bbox]
    row_start: int
    col_start: int
    rowspan: int
    colspan: int

    def __init__(self, text, bbox, row_start, col_start, rowspan, colspan):
        self.text = text
        self.bbox = bbox
        self.row_start = row_start
        self.col_start = col_start
        self.rowspan = rowspan
        self.colspan = colspan

    @staticmethod
    def from_bbox(cell, row_start, col_start, rowspan, colspan):
        return TableCell(cell.text, cell.bbox, row_start, col_start, rowspan, colspan)
