import json
from pathlib import Path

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


def load_test_data(file_name):
    p = Path(__file__).with_name(file_name)
    with open(p, "r") as f:
        ele_list = []
        for line in f:
            line = line.strip()
            line = "{" + line + "}"
            # print(f"{line}")
            ele = json.loads(line)
            clazz = ele["class"]
            class_id = doclaynet_labels.index(clazz)
            ele_list.append({
                "bbox": ele["bbox"],
                "score": ele["score"],
                "class": clazz,
                "class_id": class_id, })
        return ele_list


if __name__ == "__main__":
    ele_list = load_test_data("test_1.json")
    pass
