from file_group.file_group import FileGroup
from pipeline.pipeline_task import PipelineTask


class NerTask(PipelineTask):
    """实体提取"""

    def __init__(self, file_group: FileGroup, **kwargs):
        super().__init__(file_group, **kwargs)

    def extract_ner(self, src_text) -> dict:
        raise 'TODO'
