from file_group.file_group import FileGroup
from file_store import local_file_store, memory_file_store
from pipeline import Pipeline, TaskSplitPage, TaskLayout
from test.test_utils import file_group_for_test


def _pipeline_layout(file_group: FileGroup) -> Pipeline:
    """基础 pipeline, 小模型-解析文档"""
    return Pipeline(file_group=file_group, tasks=[
        TaskSplitPage,  # 分页
        TaskLayout,  # 布局检测
    ])


file_store_1 = local_file_store()
file_store_2 = memory_file_store()


def test_split_page_pipeline():
    # file_path = '../res/建筑设计防火规范GB+50016-2014（2018）.pdf'  # page_466
    # file_path = '../res/page_1.pdf'
    file_path = '../res/中华人民共和国船舶技术法规2020.pdf'  # page_61
    # file_path = '../res/内河小型船舶建造规范2022.pdf'  # page_139
    # file_path = '../res/智能船舶规范2024.pdf'  # page_105
    file_group: FileGroup = file_group_for_test(file_path, file_store_2)
    pipeline = _pipeline_layout(file_group)
    pipeline()


if __name__ == '__main__':
    test_split_page_pipeline()
