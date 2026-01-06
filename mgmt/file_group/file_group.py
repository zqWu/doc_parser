from typing import Optional, List, Union

from file_group.comp.fg_log import FileGroupLog
from file_group.comp.fg_outline import FileGroupOutline
from file_group.comp.fg_page import FileGroupPage
from file_group.comp.fg_semantic import FileGroupSemanticBlock
from file_group.data_model import (
    FileGroupMeta,
    dataclass_to_str, TaskLog, PipelineLog, OutlineInfo, PageInfo, SemanticBlock, BboxElement
)
from file_group.file_group_spec import FileGroupSpec
from file_store.abs_file_store import FileStore
from logger import get_logger

logger = get_logger(__name__)


class FileGroup:
    """
    FileGroup. 一个文档所有信息, 都存储在一个 FileGroup中. 不允许跨 fg 操作文件
    规范: FileGroupSpec
    这里描述与 FileGroupSpec对应的内存中的数据结构, 以及数据操作
    """

    def __init__(self, meta, file_store):
        self.file_store: FileStore = file_store
        self.meta: FileGroupMeta = meta
        #
        self.component_page = FileGroupPage(self)  # 页面分析
        self.component_semantic = FileGroupSemanticBlock(self)  # semantic_block
        self.component_log = FileGroupLog(self)  # 日志 buffer
        self.component_outline = FileGroupOutline(self)  # 大纲

    def save_source_doc(self, base_name, file_bytes) -> str:
        """保存源文档, 并得到 uri (比如本地地址 或 url)"""
        return self.file_store.save_file(self.meta.doc_id, base_name, file_bytes)

    def get_doc_url(self):
        """获取 source_document_url"""
        rel_path = self.meta.source_doc_name
        return self.file_store.url_of(self.meta.doc_id, rel_path)

    def load_source_doc(self):
        """读取 source doc"""
        rel_path = self.meta.source_doc_name
        return self.file_store.load_file(self.meta.doc_id, rel_path)

    def save_meta(self) -> None:
        """保存 meta"""
        self.file_store.save_file_str(self.meta.doc_id, FileGroupSpec.path_meta, dataclass_to_str(self.meta))

    def require_write_lock(self) -> bool:
        return self.file_store.require_write_lock(self.meta.doc_id)

    def release_write_lock(self) -> None:
        self.file_store.release_write_lock(self.meta.doc_id)

    def persist(self) -> None:
        self.file_store.persist(doc_id=self.meta.doc_id)

    def append_task_log_delimiter(self) -> None:
        """在日志文件上添加 delimiter(分隔符)"""
        return self.component_log.append_task_log_delimiter()

    def append_task_log_line(self, log_line: TaskLog) -> None:
        """添加一行 task 日志"""
        return self.component_log.append_task_log_line(log_line)

    def load_pipeline_log(self) -> Optional[PipelineLog]:
        """加载 pipeline日志 = 从最后一个 delimiter 到文件末尾的 task_log"""
        return self.component_log.load_pipeline_log()

    def set_outline(self, outline_list: List[OutlineInfo]) -> None:
        """保存大纲信息"""
        return self.component_outline.set_outline(outline_list)

    def get_outline(self) -> List[OutlineInfo]:
        """获取大纲信息"""
        return self.component_outline.get_outline()

    def save_page_img_file(self, page_num, img_byte) -> str:
        """保存每一页的图片"""
        return self.component_page.save_page_img_file(page_num, img_byte)

    def get_page_img_bytes(self, page_num):
        return self.component_page.get_page_img_bytes(page_num)

    def save_page_img_layout_file(self, page_num, img_byte) -> str:
        """保存每一页的 layout图片 = 原始页面图 + layout信息 """
        return self.component_page.save_page_img_layout_file(page_num, img_byte)

    def save_page_element_img(self, page_num, element_id, img_byte):
        """保存 BboxElement图片"""
        return self.component_page.save_page_element_img(page_num, element_id, img_byte)

    def save_page_info(self, page_info: Union[PageInfo, List[PageInfo]]) -> None:
        """保存 PageInfo / List[PageInfo] """
        return self.component_page.save_page_info(page_info)

    def save_page_info_init(self, page_info: PageInfo) -> None:
        """保存 未人工编辑过的 PageInfo 备份信息"""
        return self.component_page.save_page_info_init(page_info)

    def get_page_info(self, page_num: int) -> Optional[PageInfo]:
        return self.component_page.get_page_info(page_num)

    def find_bbox_element(self, page_num, ele_id) -> Optional[BboxElement]:
        return self.component_page.find_bbox_element(page_num, ele_id)

    def load_page_cv2_image(self, page_num: int):
        """获取一页图片"""
        return self.component_page.load_page_cv2_image(page_num)

    def get_all_pages(self) -> List[PageInfo]:
        """获取全部 PageInfo"""
        return self.component_page.get_all_pages()

    def save_semantic_block(self, blocks: List[SemanticBlock]) -> None:
        """保存 语义分块 """
        return self.component_semantic.save_semantic_block(blocks)

    def get_semantic_block(self) -> List[SemanticBlock]:
        """获取 语义分块 """
        return self.component_semantic.get_semantic_block()

    def save_doc_markdown(self, content: str) -> None:
        """保存 markdown """
        return self.component_semantic.save_doc_markdown(content)

    def get_doc_markdown(self) -> str:
        """获取 markdown """
        return self.component_semantic.get_doc_markdown()

    def save_chunks(self, content: str):
        return self.component_semantic.save_chunks(content)

    def get_chunks(self) -> str:
        return self.component_semantic.get_chunks()
