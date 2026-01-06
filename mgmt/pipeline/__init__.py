from file_group.file_group import FileGroup
from pipeline.pipeline import Pipeline
from pipeline.task_merge.task_merge_element import TaskMergeElement
from pipeline.task_outline.extract.task_outline_v2 import TaskOutlineV2
from pipeline.task_parse.task_layout import TaskLayout
from pipeline.task_parse.task_parse_content import TaskParseContent
from pipeline.task_parse.task_split_page import TaskSplitPage
from pipeline.task_translate.task_translate import TaskTranslate


def basic_parse_pipeline(file_group: FileGroup) -> Pipeline:
    """基础 pipeline, 小模型-解析文档"""
    return Pipeline(file_group=file_group, tasks=[
        # 模型工作
        TaskSplitPage,  # 文档切片
        TaskLayout,  # 布局检测
        TaskParseContent,  # 文档解析
    ])


def parse_confirmed_pipeline(file_group: FileGroup) -> Pipeline:
    """
    触发 markdown 生成
    """
    return Pipeline(file_group=file_group,
                    tasks=[
                        TaskMergeElement,  # 文档块合并
                        # TaskOutlineV2,  # TaskOutlineV1, TaskOutlineV2 # 识别大纲
                        TaskTranslate,  # 文本转换
                    ],
                    is_resume=False)
