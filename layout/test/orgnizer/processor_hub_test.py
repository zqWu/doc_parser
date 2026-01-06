import os
import shutil
from pathlib import Path

import cv2

from organizer.page_element_viewer import PageElementViewer, predict_label
from organizer.processor_hub import process_instances
from predictor import Predictor
from project_root_dir import relative_path_in_root

predictor = Predictor(
    seq_id=9,
    cuda_id='1',
    # 目前后处理耦合了 doclaynet的模型 label, 所以不支持 cdla_v1
    # config_file=relative_path_in_root('models/cdla_v1/configs/cascade/cascade_dit_base.yaml'),
    # model_path=relative_path_in_root('models/cdla_v1/model.pth'),
    # 目前后处理耦合了 doclaynet的模型 label, 所以不支持 cdla_v1

    # config_file=relative_path_in_root('models/doclaynet_v1/configs/cascade/cascade_dit_base.yaml'),
    # model_path=relative_path_in_root('models/doclaynet_v1/model.pth'),
    config_file=relative_path_in_root('models/doclaynet_v2/configs/cascade/cascade_dit_base.yaml'),
    model_path=relative_path_in_root('models/doclaynet_v2/model.pth'),
)


def remove_directory(directory_path):
    try:
        shutil.rmtree(directory_path)
        print(f"Directory '{directory_path}' successfully removed.")
    except Exception as e:
        print(f"Error while removing directory '{directory_path}': {e}")


def _draw_bbox(image_path):
    print(f'draw bbox {image_path}')
    file_basename = os.path.basename(image_path)
    output_path = str(Path.joinpath(Path('output'), file_basename))
    if not os.path.exists(os.path.dirname(output_path)):
        os.mkdir(os.path.dirname(output_path))

    img = cv2.imread(image_path)
    instance = predictor(cv2_image=img)
    pe = process_instances("doclaynet", instance, img)
    viewer = PageElementViewer(img)
    last_img = viewer.process(pe)
    cv2.imwrite(output_path, last_img)


def test_draw_bbox():
    """单张图片: 预测 + 后处理, 绘制出来 """
    image_path = relative_path_in_root('test_images/weird3.png')
    _draw_bbox(image_path)


def test_draw_bbox_regression():
    """全部图片: 预测 + 后处理, 绘制出来 """
    image_folder = relative_path_in_root('test_images')
    for a_file in os.listdir(image_folder):
        file_path = str(Path.joinpath(Path(image_folder), a_file))
        if os.path.isfile(file_path):
            _draw_bbox(file_path)
