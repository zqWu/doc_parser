"""
- https://huggingface.co/microsoft/table-transformer-detection
- https://huggingface.co/microsoft/table-transformer-structure-recognition-v1.1-all/tree/main
- https://github.com/microsoft/table-transformer
- https://github.com/microsoft/table-transformer/blob/main/docs/INFERENCE.md
- https://huggingface.co/bsmock/TATR-v1.1-All
- https://github.com/microsoft/table-transformer/issues/158
- https://github.com/NielsRogge/Transformers-Tutorials/blob/master/Table%20Transformer/Inference_with_Table_Transformer_(TATR)_for_parsing_tables.ipynb
"""
from typing import List

import cv2
import torch
from PIL import Image
from torchvision import transforms
from transformers import TableTransformerForObjectDetection

from data_model import Bbox, ObjectInstance
from models import local_model_path

device = "cuda" if torch.cuda.is_available() else "cpu"

model_local_path = local_model_path('hf_tatr')  # <project_root>/models/hf_tatr
structure_model = TableTransformerForObjectDetection.from_pretrained(model_local_path)

structure_model.to(device)

structure_id2label = {0: 'table',
                      1: 'table column',
                      2: 'table row',
                      3: 'table column header',
                      4: 'table projected row header',
                      5: 'table spanning cell',
                      6: 'no object'}

class_thresholds = {
    "table": 0.5,
    "table column": 0.5,
    "table row": 0.5,
    "table column header": 0.5,
    "table projected row header": 0.5,
    "table spanning cell": 0.5,
    "no object": 10
}


def _box_cxcywh_to_xyxy(x):
    x_c, y_c, w, h = x.unbind(-1)
    b = [(x_c - 0.5 * w), (y_c - 0.5 * h), (x_c + 0.5 * w), (y_c + 0.5 * h)]
    return torch.stack(b, dim=1)


def _rescale_bboxes(out_bbox, size):
    img_w, img_h = size
    b = _box_cxcywh_to_xyxy(out_bbox)
    b = b * torch.tensor([img_w, img_h, img_w, img_h], dtype=torch.float32)
    return b


def _outputs_to_objects(outputs, img_size, id2label) -> List[ObjectInstance]:
    m = outputs.logits.softmax(-1).max(-1)
    pred_labels = list(m.indices.detach().cpu().numpy())[0]
    pred_scores = list(m.values.detach().cpu().numpy())[0]
    pred_bboxes = outputs['pred_boxes'].detach().cpu()[0]
    pred_bboxes = [elem.tolist() for elem in _rescale_bboxes(pred_bboxes, img_size)]

    objects = []
    for label, score, bbox in zip(pred_labels, pred_scores, pred_bboxes):
        class_label = id2label[int(label)]

        if (not class_label == 'no object') and (score > class_thresholds[class_label]):
            # objects.append({'label': class_label, 'score': float(score), 'bbox': [float(elem) for elem in bbox]})
            bbox = Bbox(*[float(elem) for elem in bbox])
            instance = ObjectInstance(class_label, float(score), bbox)
            objects.append(instance)

    return objects


structure_transform = transforms.Compose([
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])


def parse_table_structure(cv2_img) -> List[ObjectInstance]:
    # cv2 => PIL.Image
    img = cv2.cvtColor(cv2_img, cv2.COLOR_BGR2RGB)
    cropped_table = Image.fromarray(img)

    pixel_values = structure_transform(cropped_table).unsqueeze(0)
    pixel_values = pixel_values.to(device)
    with torch.no_grad():
        outputs = structure_model(pixel_values)

    objects = _outputs_to_objects(outputs, cropped_table.size, structure_id2label)
    return objects
