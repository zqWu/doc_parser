import cv2
from PIL import Image

from organizer.layout_generator import BboxSpatialReorder
from organizer.utils import crop_cv2_image
from organizer.utils import crop_pil_image
from organizer.utils import grid_statistics
from organizer.utils import intersection_area
from organizer.utils import longest_zero_sublist
from organizer.utils import zero_sublist


def test_intersection_1():
    # 无交集1
    bbox1 = [0, 0, 10, 10]
    bbox2 = [20, 20, 30, 30]
    dx, dy, ds = intersection_area(bbox1, bbox2)
    print(f"dx={dx}, dy={dy}, ds={ds}")  # dx=-10, dy=-10, ds=0

    # 无交集2
    bbox1 = [0, 0, 10, 10]
    bbox2 = [10, 0, 20, 10]
    dx, dy, ds = intersection_area(bbox1, bbox2)
    print(f"dx={dx}, dy={dy}, ds={ds}")  # dx=0, dy=10, ds=0


def test_crop_1():
    image_name = "../../test_images/layout_0.png"
    bbox = (143, 853, 1197, 1103)
    pil_image = Image.open(image_name)
    crop1 = crop_pil_image(pil_image, bbox)
    crop1.save("crop1.jpg")


def test_crop_2():
    image_name = "../../test_images/layout_0.png"
    bbox = (143, 853, 1197, 1103)
    cv2_image = cv2.imread(image_name)
    crop2 = crop_cv2_image(cv2_image, bbox)
    cv2.imwrite("./crop2.png", crop2)


def test_crop_3():
    image_name = "../../test_images/layout_0.png"
    start_y, end_y, start_x, end_x = 853, 1103, 143, 1197
    cv2_image = cv2.imread(image_name)
    crop2 = cv2_image[start_y:end_y, start_x:end_x]
    output_path = "./crop3.png"
    cv2.imwrite(output_path, crop2)


def test_longest_zero_sublist():
    g_idx_begin, g_idx_end, g_max_len = longest_zero_sublist([0, 0, 0])
    print(f"g_idx_begin={g_idx_begin}, g_idx_end={g_idx_end}, g_max_len={g_max_len}")

    g_idx_begin, g_idx_end, g_max_len = longest_zero_sublist([0, 0, 0, 1])
    print(f"g_idx_begin={g_idx_begin}, g_idx_end={g_idx_end}, g_max_len={g_max_len}")

    g_idx_begin, g_idx_end, g_max_len = longest_zero_sublist([0, 1, 0, 0])
    print(f"g_idx_begin={g_idx_begin}, g_idx_end={g_idx_end}, g_max_len={g_max_len}")

    g_idx_begin, g_idx_end, g_max_len = longest_zero_sublist([0, 1, 0, 0, 1, 0, 0, 0])
    print(f"g_idx_begin={g_idx_begin}, g_idx_end={g_idx_end}, g_max_len={g_max_len}")


def _grid_statistics_common(list_box):
    x_stride, y_stride = 10, 10
    x_min, y_min, x_grid, y_grid, _, _ = grid_statistics(list_box, x_stride, y_stride)
    # 首先寻找 x 方向的 空白 grid: 在 x_grid中, 查找最长子序列, 该子序列元素都=0
    print(f"x_min={x_min}, y_min={y_min}")
    # print(f"x_min={x_min}, y_min={y_min}, x_grid={x_grid}, y_grid={y_grid}")
    # x_grid 检测
    g_idx_begin, g_idx_end, g_max_len = longest_zero_sublist(x_grid)
    if g_max_len > 0:
        pos_begin = g_idx_begin * x_stride + x_min
        pos_end = g_idx_end * x_stride + x_min

        print(
            f"""x方向检测: 
                pos_begin={pos_begin}, 
                pos_end={pos_end}, 
                left/stride/right={g_idx_begin + 1}/{g_idx_end - g_idx_begin}/{len(x_grid) - g_idx_end}
""")

    # y_grid 检测
    g_idx_begin, g_idx_end, g_max_len = longest_zero_sublist(y_grid)
    if g_max_len > 0:
        pos_begin = g_idx_begin * y_stride + y_min
        pos_end = g_idx_end * y_stride + y_min
        print(
            f"""y方向检测: 
                pos_begin={pos_begin},
                x_end={pos_end}, 
                left/stride/right={g_idx_begin + 1}/{g_idx_end - g_idx_begin}/{len(y_grid) - g_idx_end}
""")


def test_grid_statistics_1():
    """test_1.jpg的坐标, 去除了 page_header/ page_footer"""
    list_box = [
        [143.60962, 531.4745, 1034.2838, 735.2725],
        [144.47481, 791.25146, 1033.849, 1038.3099],
        [142.98753, 1095.4473, 1033.3287, 1386.3453],
        [143.35089, 1485.2638, 999.3072, 1688.6595],
        [140.97495, 1784.2672, 1047.9199, 2167.2698],
        [143.04375, 1441.6166, 276.19742, 1472.154],
        [143.09802, 477.05298, 291.3062, 516.6907],
        [143.3237, 1746.054, 993.01056, 1775.2987],
        [1070.1736, 1895.2712, 1271.0128, 1922.892],
        [1068.0432, 489.9142, 1524.5457, 785.1115],
        [1069.571, 1488.2399, 1514.02, 1776.168],
        [1069.4614, 1307.6832, 1522.9586, 1395.7698],
        [1070.4036, 1450.5026, 1179.7296, 1479.8647],
        [155.3842, 221.67154, 412.70355, 262.01718],
        [142.81613, 378.69882, 951.9813, 429.4495],
        [1074.4296, 842.0075, 1264.4395, 869.18616],
        [824.81964, 223.5716, 1043.6257, 260.34073],
        [1181.6129, 224.19846, 1509.9398, 260.89053],
        [1244.6023, 309.74612, 1343.7411, 357.70248],
        [143.09496, 308.54385, 532.47034, 338.22253],
        [1170.272, 407.73764, 1347.0333, 431.59332],
        [1069.4673, 1930.896, 1380.5753, 1989.3971],
        [1068.2222, 888.44183, 1515.2413, 1400.5945],
    ]
    _grid_statistics_common(list_box)


def test_grid_statistics_2():
    """test_2.jpg的坐标"""
    list_box = [
        [142.822, 1157.609, 1194.793, 1489.853],
        [143.989, 853.011, 1196.526, 1102.056],
        [142.48, 200.083, 880.679, 232.038],
        [154.103, 328.995, 766.869, 766.43],
        [855.036, 286.159, 1400.117, 319.801],
        [143.828, 1546.744, 599.583, 1580.328],
        [143.783, 286.202, 661.145, 319.808],
        [855.837, 1546.8, 1431.445, 1580.086],
        [143.709, 2073.842, 449.831, 2099.892],
        [144.184, 770.095, 450.46, 796.602],
        [856.378, 2073.06, 1164.16, 2099.869],
        [856.419, 770.577, 1163.724, 796.888],
        [851.439, 1583.956, 1510.721, 2101.876],
        [140.642, 1580.487, 803.469, 2098.657],
        [855.569, 316.16, 1510.224, 791.075],
    ]
    _grid_statistics_common(list_box)


def test_grid_statistics_9():
    """test_9.jpg的坐标"""
    list_box = [
        [845.934, 833.295, 1519.816, 2022.807],
        [139.852, 279.62, 816.188, 1318.202],
        [848.727, 281.009, 1520.663, 802.229],
        [139.086, 1346.914, 816.288, 2025.517],
        [141.469, 241.191, 556.271, 278.605],
        [148.912, 2033.862, 377.52, 2064.183],
    ]
    _grid_statistics_common(list_box)


def test_spatial_bbox_order_5():
    from .layout_data_4_test.load_test_element import load_test_data
    list_of_json = load_test_data("test_5.json")
    skip_labels = ["Page-header", "Page-footer"]
    list_bbox = []
    for ele in list_of_json:
        if ele["class"] in skip_labels:
            continue
        list_bbox.append(ele["bbox"])

    spliter = BboxSpatialReorder()
    result_tree = spliter.split_to_tree(list_bbox)
    pass


def test_spatial_bbox_order_12():
    from .layout_data_4_test.load_test_element import load_test_data
    list_of_json = load_test_data("test_12.json")
    skip_labels = ["Page-header", "Page-footer"]
    list_bbox = []
    for ele in list_of_json:
        if ele["class"] in skip_labels:
            continue
        list_bbox.append(ele["bbox"])

    spliter = BboxSpatialReorder()
    result_tree = spliter.split_to_tree(list_bbox)
    pass


def test_aa():
    one_list = [0, 0, 3, 4, 0, 1]  # => [ (0,2), (4,5) ]
    zero_list = zero_sublist(one_list)
    print(zero_list)
