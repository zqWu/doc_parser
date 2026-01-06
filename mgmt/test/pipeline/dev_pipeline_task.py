import unittest

from file_group.file_group_utils import load_from_fs
from file_store import local_file_store, s3_file_store
from logger import get_logger
from pipeline import Pipeline, TaskSplitPage, TaskLayout, TaskParseContent
from pipeline.task_merge.task_merge_element import TaskMergeElement
from pipeline.task_outline.extract.task_outline_v2 import TaskOutlineV2
from pipeline.task_translate.task_translate import TaskTranslate
from test.test_utils import file_group_for_test
from dotenv import load_dotenv

logger = get_logger(__name__)
load_dotenv()

all_tasks = [
    # 模型工作
    TaskSplitPage,  # 文档切片
    TaskLayout,  # 布局检测
    TaskParseContent,  # 文档解析

    # 代码工作
    TaskMergeElement,  # 文档块合并
    TaskOutlineV2,  # TaskOutlineV1, TaskOutlineV2 # 识别大纲

    # 最后转换成 chunk
    TaskTranslate,  # 文本转换
]


class DevPipelineSuit(unittest.TestCase):
    """ 这个是开发辅助类 """
    file_store = local_file_store()
    # file_store = s3_file_store()

    # file_store = s3_file_store()
    file_path = '../res/synthesis_pdf/result.pdf'  # page_2
    # file_path = '../res/中华人民共和国船舶技术法规2020.pdf'  # page_61
    # file_path = '../res/建筑设计防火规范GB+50016-2014（2018）.pdf'  # page_466
    # file_path = '../res/GB50016-2014(2018年版)：建筑设计防火规范(2018年版).pdf'  # page_464
    doc_id = '2024_03_26_11_23_58_3cc8c62b_1a64_49a2_b2a4_3c1b9df09167'

    def test_stage_1(self, file_path=file_path):
        file_group = file_group_for_test(file_path, self.file_store)
        pipeline = Pipeline(file_group=file_group, tasks=[
            TaskSplitPage,  # 文档切片
            TaskLayout,  # 布局检测
            TaskParseContent,  # 文档解析
            TaskMergeElement,  # 文档块合并
            # TaskOutlineV2,  # TaskOutlineV1, TaskOutlineV2 # 识别大纲
            TaskTranslate,  # 文本转换
        ])
        err_msg = pipeline()
        print(f'stage_1: doc_id={file_group.meta.doc_id}')
        print(f'stage_1: err_msg={err_msg}')

    def test_stage_2(self):
        doc_id = self.doc_id
        print(f'doc_id={doc_id}')
        file_group = load_from_fs(doc_id, self.file_store)
        file_group.release_write_lock()  # 因为是手动, 可能暴力停止锁未释放

        pipeline = Pipeline(file_group=file_group, tasks=[
            # TaskSplitPage,
            # TaskLayout,
            # TaskParseContent,
            # TaskMergeElement,
            # # TaskOutlineV2,  # TaskOutlineV1, #
            TaskTranslate,
        ])
        err_msg = pipeline()
        print(f'stage_2: {err_msg}')
