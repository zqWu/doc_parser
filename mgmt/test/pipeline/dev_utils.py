from pathlib import Path
from typing import List

import fitz
from PIL import Image

from common.utils import image_byte_to_pil_image, crop_pil_image
from file_group.data_model import PageInfo
from file_group.file_group import FileGroup
from file_group.file_group_utils import load_from_fs
from file_store import FileStore, local_file_store
from project_root_dir import relative_path_in_root


def img_to_pdf(img_path_list: List[str], save_path):
    doc = fitz.Document(filetype="pdf")
    for img_path_list in img_path_list:
        img = fitz.Document(img_path_list)
        img_pdf = fitz.Document("pdf", img.convert_to_pdf())
        doc.insert_pdf(img_pdf)
    doc.save(save_path)
    doc.close()


def synthesis_pdf():
    img_path_list = [
        relative_path_in_root('test/res/synthesis_pdf/page_1.png'),
        relative_path_in_root('test/res/synthesis_pdf/page_2.png'),
    ]
    save_path = relative_path_in_root('test/res/synthesis_pdf/result.pdf')
    img_to_pdf(img_path_list, save_path)


def image_crop_bbox():
    image_name = relative_path_in_root('test/res/output/page.png')
    bbox = (818, 2172, 844, 2201)
    pil_image = Image.open(image_name)
    crop1 = pil_image.crop(bbox)

    image_save_as = relative_path_in_root('test/res/output/crop1.png')
    crop1.save(image_save_as)


def massive_crop_bbox(doc_id: str,
                      labels: List[str],
                      file_store: FileStore = local_file_store()):
    """大规模切图, 用于调试. 切图结果保存到本地
    :param doc_id
    :param labels 需要的哪些标签
    :param file_store
    """
    fg: FileGroup = load_from_fs(doc_id, file_store)
    if not fg:
        raise ValueError(f'不存在的 doc_id={doc_id}')

    rel_path = f'test/res/output/massive_crop_bbox'
    folder_path = Path(relative_path_in_root(rel_path))
    folder_path.mkdir(parents=True, exist_ok=True)

    pages: List[PageInfo] = fg.get_all_pages()
    for a_page_info in pages:
        page_num = a_page_info.page_num
        page_img_bytes = fg.get_page_img_bytes(page_num)
        pil_image = image_byte_to_pil_image(page_img_bytes)
        for ele in a_page_info.elements:
            if ele.label not in labels:
                continue
            bbox_img = crop_pil_image(pil_image, ele.bbox)
            image_save_as = relative_path_in_root(f'{rel_path}/page_{page_num}_{ele.seq}.png')
            bbox_img.save(image_save_as)


def crop_bbox_from_page(doc_id: str,
                        page_num: int,
                        seq_list: List[int],
                        file_store: FileStore = local_file_store()):
    fg: FileGroup = load_from_fs(doc_id, file_store)
    if not fg:
        raise ValueError(f'不存在的 doc_id={doc_id}')
    #
    rel_path = f'test/res/output/massive_crop_bbox'
    folder_path = Path(relative_path_in_root(rel_path))
    folder_path.mkdir(parents=True, exist_ok=True)
    #
    a_page_info: PageInfo = fg.get_page_info(page_num)
    #
    page_num = a_page_info.page_num
    page_img_bytes = fg.get_page_img_bytes(page_num)
    pil_image = image_byte_to_pil_image(page_img_bytes)
    for ele in a_page_info.elements:
        if ele.seq in seq_list:
            bbox_img = crop_pil_image(pil_image, ele.bbox)
            image_save_as = relative_path_in_root(f'{rel_path}/page_{page_num}_{ele.seq}.png')
            bbox_img.save(image_save_as)


if __name__ == '__main__':
    # synthesis_pdf()
    # image_crop_bbox()

    # massive_crop_bbox(
    #     doc_id='2024_03_26_11_54_52_d41f3116_bbe0_4850_8464_7894cf7e9a2e',
    #     labels=BboxLabel.text_related_labels()
    # )

    crop_bbox_from_page(
        doc_id='2024_03_25_14_45_14_aabf200f_3f81_4403_b1bd_38802f18d38f',
        page_num=54,
        seq_list=[6]
    )
