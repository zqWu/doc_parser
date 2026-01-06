from .predictor import Predictor

"""
predictor模块是模型的推理模块
输入是 image
输出是 instances
结构如下
image_size = (111,111)
pred_boxes      = [ [box1], [box2], ... [box_N] ]
scores          = [ 0.99,   0.99,   ... 0.98    ]
pred_classes    = [ 每个bbox所属类目 ]
pred_masks      = [ [像素点mask], ... ] 这个目前不用关注

调用方法

    predictor = Predictor()
    # predictor = Predictor(seq_id = 1, env_cuda_devices = '0') # 使用 cuda:0
    # predictor = Predictor(seq_id = 1, env_cuda_devices = None) # 使用 cpu
    img = cv2.imread(image_path)
    instance = predictor(cv2_image=img)
    instance = instance.to("cpu")
"""
