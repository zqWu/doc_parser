import requests


def predict_one_image(local_file_url):
    """predict 单张图片 """
    # local_file_url类似 = /data/upload/3/530ece0e-layout_9.png
    # 这个是个本地文件地址, 需要自己映射, 可以共享 label-studio的 文件夹
    files = [('file', open(local_file_url, 'rb'))]
    print(f"type(files[0]={type(files[0])}")
    r = requests.post(url='http://120.132.117.123:22010/debug_api/auto_label', files=files)
    print(f'image={local_file_url}, result={r.json()}')
    predict_labels = r.json()  # {img_width, img_height, elements:[ {bbox: [left,top,right,bottom], label: xxx, score:xxx }]}
    return predict_labels


class MySpecificLabel:
    def __init__(self):
        pass

    def process(self, predict_labels):
        if predict_labels is None:
            return []

        predict_0 = {
            'id': 1,
            'was_cancelled': False,
            'ground_truth': False,
            'created_at': '2024-01-02T04:13:40.293631Z',
            'updated_at': '2024-01-02T04:13:40.293653Z',
            'draft_created_at': '2024-01-02T04:03:12.261402Z',
            'import_id': None,
            'last_action': None,
            'task': 17,
            'project': 3,
            'updated_by': 1,
            'parent_prediction': None,
            'parent_annotation': None,
            'last_created_by': None,
            'result': []
        }
        img_width = predict_labels['img_width']
        img_height = predict_labels['img_height']

        for ele in predict_labels['elements']:
            left, top, right, btm = ele['bbox']
            label = ele['label']
            one_result = {
                'original_width': img_width,
                'original_height': img_height,
                'image_rotation': 0,
                'value': {
                    'x': float(left) * 100 / img_width,
                    'y': float(top) * 100 / img_height,
                    'width': float(right - left) * 100 / img_width,
                    'height': float(btm - top) * 100 / img_height,
                    'rotation': 0,
                    'rectanglelabels': [label]
                }
            }
            predict_0['result'].append(one_result)

        return [predict_0]


predict_labels = predict_one_image('./module_lib/test_images/layout_9.png')
predictions = MySpecificLabel().process(predict_labels)
print(predictions)
