from ext_api.llm_openai.llm_api import LlmAPI
from file_group.file_group import FileGroup
from pipeline.pipeline_task import PipelineTask

llm_api = LlmAPI()


class SummaryTask(PipelineTask):
    """进行总结"""

    def __init__(self, file_group: FileGroup, **kwargs):
        super().__init__(file_group, **kwargs)

    def summary(self, src_txt) -> str:
        raise 'TODO'
