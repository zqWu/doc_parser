import os.path

import cv2
import numpy  # 打印 bbox, score

from detectron2.data import MetadataCatalog
from detectron2.utils.visualizer import Visualizer, ColorMode
from predictor import Predictor
from project_root_dir import relative_path_in_root

"""doclaynet_labels"""
labels = [
    "_background_",
    "Text",
    "Title",
    "Figure",
    "Figure caption",
    "Table",
    "Table caption",
    "Header",
    "Footer",
    "Reference",
    "Equation",
]

predictor = Predictor(
    seq_id=9,
    cuda_id='1',
    config_file=relative_path_in_root('models/cdla_v1/configs/cascade/cascade_dit_base.yaml'),
    model_path=relative_path_in_root('models/cdla_v1/model.pth'),
)


def test_1():
    image_path = '../../test_images/weird3.png'
    file_basename = os.path.basename(image_path)
    output_path = f'output/cdla_v1/{file_basename}'
    if not os.path.exists(os.path.dirname(output_path)):
        os.mkdir(os.path.dirname(output_path))

    img = cv2.imread(image_path)
    instance = predictor(cv2_image=img)
    instance = instance.to("cpu")

    numpy.set_printoptions(precision=1, suppress=True)
    for i, (box, score, class_idx) in enumerate(zip(instance.pred_boxes, instance.scores, instance.pred_classes)):
        bbox = box.numpy()
        print(
            f'"bbox": [{bbox[0]:6.1f}, {bbox[1]:6.1f}, {bbox[2]:6.1f}, {bbox[3]:6.1f}], "score": {score.numpy():.3f}, "class": "{labels[class_idx]}"')

    # 画框展示, 这个不是核心功能
    md = MetadataCatalog.get("foo")
    md.set(thing_classes=labels)
    v = Visualizer(img[:, :, ::-1], md, scale=1.0, instance_mode=ColorMode.SEGMENTATION)
    result = v.draw_instance_predictions(instance)
    result_image = result.get_image()[:, :, ::-1]
    # save
    cv2.imwrite(output_path, result_image)
