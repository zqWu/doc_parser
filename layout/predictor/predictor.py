import os
import pathlib
from typing import Optional

import torch

from detectron2.config import get_cfg
from detectron2.engine import DefaultPredictor
from logger import get_logger
from .ditod import add_vit_config

logger = get_logger(__name__)


class Predictor:

    def __init__(self,
                 seq_id: int = 1,
                 cuda_id: Optional[str] = '0',
                 config_file=None,
                 model_path=None,
                 ):
        print(f'init Predictor, seq={seq_id}, cuda_id={cuda_id}')
        """
        seq_id: 所有的 Predictor都有编号, 从1开始
        cuda_id='0', 使用哪个 cuda device
        """
        self.seq_id = seq_id
        self.cuda_id = cuda_id
        self.device = 'cuda' if torch.cuda.is_available() and cuda_id is not None else 'cpu'

        if cuda_id is not None:
            os.environ['CUDA_VISIBLE_DEVICES'] = cuda_id
        else:
            if 'CUDA_VISIBLE_DEVICES' in os.environ:
                del os.environ['CUDA_VISIBLE_DEVICES']

        curr_dir = pathlib.Path(__file__).resolve().parent
        if config_file is None:
            config_file = os.path.join(curr_dir, '../models/configs/cascade/cascade_dit_base.yaml')
        if model_path is None:
            model_path = os.path.join(curr_dir, '../models/model.pth')
        cfg_list = ['MODEL.WEIGHTS', model_path]

        # Step 1: instantiate config
        cfg = get_cfg()
        add_vit_config(cfg)
        cfg.merge_from_file(config_file)

        # Step 2: add model weights URL to config
        cfg.merge_from_list(cfg_list)

        # Step 3: set device
        # device = 'cuda' if torch.cuda.is_available() else 'cpu'
        device = 'cuda' if torch.cuda.is_available() and cuda_id is not None else 'cpu'
        cfg.MODEL.DEVICE = device

        # Step 4: define model
        self.predictor = DefaultPredictor(cfg)
        self.seq_id = seq_id

    def __call__(self, cv2_image):
        return self.predictor(cv2_image)['instances']

    def get_info(self):
        return {'seq_id': self.seq_id,
                'cuda_id': self.cuda_id,
                'device': self.device}
