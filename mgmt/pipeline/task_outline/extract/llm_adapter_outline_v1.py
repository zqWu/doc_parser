from typing import Any

from ext_api.llm_openai.llm_wrapper.llm_adapter_v1 import LlmAdapterV1
from file_group.data_model import OutlineInfo, PageInfo, BboxElement
from logger import get_logger
from pipeline.task_outline.extract.outline_utils import (
    process_outline_llm_output,
    outline_prompt_template,
    TraceInfo
)

logger = get_logger(__name__)


class LlmAdapterOutlineV1(LlmAdapterV1):

    def __init__(self, **kwargs):
        """
        kwargs['flag_debug']
        """
        super().__init__(**kwargs)

    def check_kwargs(self, *args, **kwargs):
        required_fields = ['page', 'ele', ]
        for a_key in required_fields:
            if a_key not in kwargs:
                raise ValueError(f'kwargs 必须包含{a_key}')

    def prepare_llm_input(self, *args, **kwargs) -> (str, Any):
        page, ele = kwargs['page'], kwargs['ele']
        if not ele.content:
            return None, None
        llm_input = outline_prompt_template.replace('__place_holder__', ele.content)
        return None, llm_input

    def process_llm_output(self, llm_output: str, *args, **kwargs) -> (str, Any):
        page: PageInfo = kwargs['page']
        ele: BboxElement = kwargs['ele']
        trace_info = TraceInfo(page.page_num, ele.id, ele.seq, ele.content)
        outline_info: OutlineInfo = process_outline_llm_output(llm_output, trace_info)
        return None, outline_info
