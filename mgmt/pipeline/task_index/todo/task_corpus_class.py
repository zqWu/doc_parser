from ext_api.llm_openai.llm_api import LlmAPI
from file_group.file_group import FileGroup
from pipeline.pipeline_task import PipelineTask

llm_api = LlmAPI()


class CorpusClassificationTask(PipelineTask):
    """对这个语料整体进行分类"""

    def __init__(self, file_group: FileGroup, **kwargs):
        super().__init__(file_group, **kwargs)

    def __call__(self, *args, **kwargs):
        raise 'TODO'
