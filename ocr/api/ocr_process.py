import cv2
from paddleocr import PaddleOCR
from models import local_model_path

# 初始化 OCR 模型
engine = PaddleOCR(
    use_angle_cls=False,  # 是否使用方向分类器
    lang='ch',
    use_gpu=True,
    det_db_unclip_ratio=1.4,  # 与文字边缘识别相关
    debug=False,
    show_log=True,  # False,
    use_mp=True,  # 是否开启多进程预测 | false
    total_process_num=1,  # 多进程数
    ocr_version='PP-OCRv4',
    cls_model_dir=local_model_path('cls_model_dir'),  # 文本方向分类
    det_model_dir=local_model_path('det_model_dir'),  # 文本检测
    rec_model_dir=local_model_path('rec_model_dir'),  # 文本识别,
    # rec_model_dir=local_model_path('ch_PP-OCRv4_rec_server_infer'),  # 文本识别, server版本, 需要 gpu/cudnn
)


def check_text_boxes(boxes, threshold_x=20, threshold_y=10):
    # 遍历排序后的文本框
    current_group = [boxes[0]]
    for box in boxes[1:]:
        # 获取当前文本框的横纵坐标
        box_x = box[0][0]
        box_y = box[1][1]

        # 获取当前分组中最后一个文本框的横纵坐标
        last_box_x = current_group[-1][1][0]
        last_box_y = current_group[-1][1][1]

        # 计算当前文本框与前一个文本框的横纵坐标差值
        x_diff = abs(box_x - last_box_x)
        y_diff = abs(box_y - last_box_y)

        # 如果差值小于阈值，则认为它们属于同一行文本
        if y_diff <= threshold_y and x_diff <= threshold_x:
            return True

    # 如果遍历完成后没有发现异常情况，则返回False
    return False


def add_border_to_image(image, border_size=10):
    # 生成边界填充
    bordered_image = cv2.copyMakeBorder(image, border_size, border_size, border_size,
                                        border_size, cv2.BORDER_CONSTANT, value=(255, 255, 255))

    return bordered_image


def cut_border_to_image(image, border_size=10):
    # 边界删除
    img_cropped = image[border_size:-border_size, border_size:-border_size]

    # 返回结果
    return img_cropped


def process_result_border(result, border_size=10):
    for a in result:
        for b in a:
            boxes = b[0]
            for box in boxes:
                if box[0] > border_size:
                    box[0] = box[0] - border_size
                else:
                    box[0] = 0
                if box[1] > border_size:
                    box[1] = box[1] - border_size
                else:
                    box[1] = 0
    return result


# 多行文本处理的版本保存于2024-2-21
def process_result_format(result):
    num_boxes = len(result[0])
    chunks = [[]]

    for i in range(num_boxes):
        current_box = result[0][i][0]
        text = result[0][i][1][0]
        score = result[0][i][1][1]
        is_same_line = False

        # 如果是第一个文本框，则直接添加到 chunks 中
        if i == 0:
            h_min = h_max = current_box[3][1] - current_box[0][1]
            chunks[0].append([current_box, (text, score), (h_min, h_max)])
            continue

        prev_box = result[0][i - 1][0]
        prev_text = chunks[0][0][1][0]
        prev_score = chunks[0][0][1][1]

        current_h = current_box[3][1] - current_box[0][1]

        if not i == 0:
            is_same_line = check_chunk([prev_box, current_box])

        # 如果是同一行文本，则合并文本并将 score 替换为最小值
        min_score = min(score, prev_score)
        h_min = min(current_h, h_min)
        h_max = max(current_h, h_max)
        combined_box = [
            [min(current_box[0][0], prev_box[0][0]), min(current_box[0][1], prev_box[1][1])],
            [max(current_box[1][0], prev_box[1][0]), min(current_box[1][1], prev_box[1][1])],
            [max(current_box[2][0], prev_box[2][0]), max(current_box[2][1], prev_box[3][1])],
            [min(current_box[3][0], prev_box[3][0]), max(current_box[3][1], prev_box[3][1])]
        ]
        if is_same_line:
            combined_text = prev_text + text
        else:
            combined_text = prev_text + "\n" + text
        chunks[0][-1] = [combined_box, (combined_text, min_score), (h_min, h_max)]

    return chunks


def format_result(result) -> (str, float, float, float):
    result_str = process_result_format(result)
    for box_inf in result_str:
        for box_info in box_inf:
            text = box_info[1][0]
            score = box_info[1][1]
            h_min = box_info[2][0]
            h_max = box_info[2][1]
            return text, score, h_min, h_max


# 多行文本处理的版本保存于2024-2-21
def check_chunk(boxes, threshold_y=10):
    # 遍历排序后的文本框
    current_group = [boxes[0]]
    for box in boxes[1:]:
        # 获取当前文本框的两个纵坐标
        box_y1 = box[0][1]
        box_y2 = box[3][1]

        # 获取当前分组中上一个文本框的两个纵坐标
        last_box_y1 = current_group[-1][0][1]
        last_box_y2 = current_group[-1][3][1]

        # 计算当前文本框与前一个文本框的两个纵坐标差值
        y1_diff = abs(box_y1 - last_box_y1)
        y2_diff = abs(box_y2 - last_box_y2)

        # 纵坐标差值之和大于阈值，则认为不是同行文本
        if y1_diff + y2_diff > threshold_y:
            return False

    # 如果遍历完成后没有发现异常情况，则返回True
    return True


def process_image_ocr(img_cv, border_size=10, cr_label=False) -> (str, float, float, float):
    img_cv2 = add_border_to_image(img_cv, border_size)
    result = engine.ocr(img_cv2, cls=True, det=True)
    if result[0] is None:
        result = engine.ocr(img_cv, cls=True, det=True)
        if result[0] is None:
            text = ""
            score = 0
            h_min = 0
            h_max = 0
        else:
            text, score, h_min, h_max = format_result(result)
    else:
        result = process_result_border(result, border_size)
        text, score, h_min, h_max = format_result(result)

    print(f'text: \n{text}\nscore: {score}\nh_min: {h_min}\nh_max: {h_max}')

    if cr_label:
        with open("../test/test_case/eval.txt", "a") as file:
            new_txt = text.replace("\n", "\\n")
            file.write(f"{img_name}   {new_txt}\n")

    return text, score, h_min, h_max


def evaluate():
    new_txt = txt.replace("\n", "\\n")
    with open('../test/test_case/eval.txt', 'r') as file:
        # 逐行读取文件内容
        found = False
        for line in file:
            # 将每行文本按空格分割，提取文件名和字符串
            parts = line.split(" ", 1)
            eval_name = parts[0].strip()
            eval_txt = parts[1].strip()
            if len(parts) > 1:
                if eval_name == img_name and eval_txt == new_txt:
                    found = True
                    break

        with open('../test/test_case/eval_res.txt', 'a') as file_res:
            if found:
                file_res.write(f"{engine_name}   {img_name}   {True}\n")
            else:
                file_res.write(f"{engine_name}   {img_name}   {False}\n")


if __name__ == '__main__':
    for i in range(0, 25):
        img_path = f"../test/test_case/eval_{i}.png"
        img_cv = cv2.imread(img_path)
        img_name = img_path.split("/")[-1]
        txt, _, _, _ = process_image_ocr(img_cv, cr_label=True)

        engine_name = "mobile ppocr"
        evaluate()

