from dataclasses import dataclass

"""labels"""
doclaynet_labels = ["Caption",
                    "Footnote",
                    "Formula",
                    "List-item",
                    "Page-footer",
                    "Page-header",
                    "Picture",
                    "Section-header",
                    "Table",
                    "Text",
                    "Title",
                    ]

doclaynet_text_labels = ["Caption",
                         "Footnote",
                         "List-item",
                         "Page-footer",
                         "Page-header",
                         "Section-header",
                         "Text",
                         "Title",
                         ]


@dataclass
class LinearLabelScore:
    label: str
    weight: float
    bias: float


"""计算 bbox优先级, 用于 bbox取舍"""
bbox_priority_parameters = [
    LinearLabelScore("List-item", weight=1.5, bias=0.2),
    LinearLabelScore("Table", weight=1.5, bias=0.1),
    LinearLabelScore("Formula", weight=1.5, bias=0.1),
    #
    LinearLabelScore("Caption", weight=1, bias=0.0),
    LinearLabelScore("Footnote", weight=1, bias=0.0),
    LinearLabelScore("Page-footer", weight=1, bias=0.0),
    LinearLabelScore("Page-header", weight=1, bias=0.0),
    LinearLabelScore("Section-header", weight=1, bias=0.0),
    LinearLabelScore("Title", weight=1, bias=0.0),
    #
    LinearLabelScore("Text", weight=1, bias=-0.1),
    LinearLabelScore("Picture", weight=1, bias=-1.0),
]
