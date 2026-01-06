import json
from typing import Optional, List, Union

from common.utils import image_byte_to_cv2_image
from file_group.data_model import PageInfo, dataclass_to_str, BboxElement, dataclass_list_to_str
from file_group.file_group_spec import FileGroupSpec
from file_store import FileStore
from logger import get_logger

logger = get_logger(__name__)


class FileGroupPage:
    def __init__(self, fg: 'FileGroup'):
        self.fg = fg
        self.file_store: FileStore = self.fg.file_store
        self.meta = self.fg.meta
        #
        self.pages: List[PageInfo] = []

    def save_page_img_file(self, page_num, img_byte) -> str:
        """保存 page.png, 并得到 uri (比如本地地址 或 url)"""
        rel_path = FileGroupSpec.get_page_image_rel_path(page_num)
        return self.file_store.save_file(self.meta.doc_id, rel_path, img_byte)

    def get_page_img_bytes(self, page_num):
        """读取png得到 bytes"""
        rel_path = FileGroupSpec.get_page_image_rel_path(page_num)
        return self.file_store.load_file(self.meta.doc_id, rel_path)

    def save_page_element_img(self, page_num, element_id, img_byte):
        rel_path = FileGroupSpec.get_page_element_image_rel_path(page_num, element_id)
        return self.file_store.save_file(self.meta.doc_id, rel_path, img_byte)

    def save_page_img_layout_file(self, page_num, img_byte) -> str:
        """保存 page_layout.png, 并得到 uri (比如本地地址 或 url)"""
        rel_path = FileGroupSpec.get_page_image_layout_rel_path(page_num)
        return self.file_store.save_file(self.meta.doc_id, rel_path, img_byte)

    def save_page_info(self, page_info: Union[PageInfo, List[PageInfo]]) -> None:
        if isinstance(page_info, PageInfo):
            page_info = [page_info]

        for a_page in page_info:
            idx, found = self._find_page_in_mem(a_page.page_num)
            if a_page.elements:
                a_page.elements.sort(key=lambda e: e.seq)
            # 更新内存
            if found:
                self.pages.remove(found)
                self.pages.insert(idx, a_page)
            else:
                self.pages.append(a_page)
            # 存储
            rel_path = FileGroupSpec.get_page_info_rel_path(a_page.page_num)
            self.file_store.save_file_str(self.meta.doc_id, rel_path, dataclass_to_str(a_page))
        #
        self._invalid_page_cache()

    def save_page_info_init(self, page_info: PageInfo) -> None:
        rel_path = FileGroupSpec.get_page_info_init_rel_path(page_info.page_num)
        self.file_store.save_file_str(self.meta.doc_id, rel_path, dataclass_to_str(page_info))

    def _find_page_in_mem(self, page_num: int):
        for idx, page in enumerate(self.pages):
            if page.page_num == page_num:
                return idx, page
        return None, None

    def _load_page_in_store(self, page_num) -> Optional[PageInfo]:
        rel_path = FileGroupSpec.get_page_info_rel_path(page_num)
        str_content = self.file_store.load_file_str(self.meta.doc_id, rel_path)
        if str_content:
            try:
                return PageInfo.deserialize_from_str_or_dict(str_content)
            except Exception as ex:
                logger.warning(f'解析 PageInfo失败 [数据结构更新 / 数据被人修改?] , str={str_content}, {ex}')

    def _load_page_cache_in_store(self) -> Optional[List[PageInfo]]:
        rel_path = FileGroupSpec.get_page_info_cache_rel_path()
        str_content = self.file_store.load_file_str(self.meta.doc_id, rel_path)
        if str_content:
            try:
                page_info_list = json.loads(str_content)
                x = []
                for e in page_info_list:
                    page_info = PageInfo.deserialize_from_str_or_dict(e)
                    x.append(page_info)
                return x
            except Exception as ex:
                logger.warning(f'解析 PageInfo失败 [数据结构更新 / 数据被人修改?] , str={str_content}, {ex}')
        return None

    def _invalid_page_cache(self):
        rel_path = FileGroupSpec.get_page_info_cache_rel_path()
        self.file_store.rm_file(self.meta.doc_id, rel_path)

    def get_page_info(self, page_num: int) -> Optional[PageInfo]:
        _, found = self._find_page_in_mem(page_num)
        if found:
            return found
        a_page = self._load_page_in_store(page_num)
        if a_page:
            self.pages.append(a_page)
        return a_page

    def get_all_pages(self) -> List[PageInfo]:
        """获取全部 pages"""
        if (self.pages is not None) and (len(self.pages) != self.meta.total_pages_num):
            # 首先从 cache中进行加载
            cached_pages = self._load_page_cache_in_store()
            if cached_pages:
                logger.debug(f'page cache hit')
                self.pages = cached_pages
            else:
                logger.debug(f'page cache miss')
                # cache miss, 逐页读取
                for page_num in range(1, self.meta.total_pages_num + 1):
                    self.get_page_info(page_num)
                # save cache
                logger.debug(f'construct page cache')
                str_content = dataclass_list_to_str(self.pages)
                cache_path = FileGroupSpec.get_page_info_cache_rel_path()
                self.file_store.save_file_str(self.meta.doc_id, cache_path, str_content)
        #
        return self.pages

    def load_page_cv2_image(self, page_num: int):
        """
        获取某页的图片
        :param page_num: 页码
        :return: cv2 image
        """
        image_byte = self.file_store.load_file(self.meta.doc_id, FileGroupSpec.get_page_image_rel_path(page_num))
        cv2_image = image_byte_to_cv2_image(image_byte)
        return cv2_image

    def _load_all_pages(self) -> None:
        total_pages_num = self.meta.total_pages_num
        self.pages = []
        for page_num in range(1, total_pages_num + 1):
            page_info = self._load_page_in_store(page_num)
            if page_info:
                self.pages.append(page_info)

    def find_bbox_element(self, page_num, ele_id) -> Optional[BboxElement]:
        page = self.get_page_info(page_num)
        if page:
            for ele in page.elements:
                if ele.id == ele_id:
                    return ele
