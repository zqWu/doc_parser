from typing import List

from ext_api.llm_openai.llm_wrapper.llm_adapter_v2 import LlmAdapterV2
from ext_api.llm_openai.llm_wrapper.llm_adapter_worker import QueueInData, QueueOutData
from file_group.data_model import PageInfo, OutlineInfo
from logger import get_logger
from pipeline.task_outline.extract.outline_utils import (
    outline_prompt_template,
    TraceInfo,
    process_outline_llm_output,
    element_may_have_outline)

logger = get_logger(__name__)


class LlmAdapterOutlineV2(LlmAdapterV2):

    def __init__(self, **kwargs):
        """
        kwargs['flag_debug']
        """
        super().__init__(**kwargs)

    def check_kwargs(self, *args, **kwargs):
        required_fields = ['pages', ]
        for a_key in required_fields:
            if a_key not in kwargs:
                raise ValueError(f'kwargs 必须包含{a_key}')

    def prepare_llm_inputs(self, *args, **kwargs) -> List[QueueInData]:
        pages: List[PageInfo] = kwargs['pages']
        result: List[QueueInData] = []
        for page in pages:
            if page.elements:
                for ele in page.elements:
                    if not element_may_have_outline(ele):
                        continue
                    llm_input = outline_prompt_template.replace('__place_holder__', ele.content)
                    extra = TraceInfo(ele.page_num, ele.id, ele.seq, ele.content)
                    data_in = QueueInData(llm_input, extra=extra)
                    result.append(data_in)
        return result

    def process_llm_outputs(self, llm_outputs: List[QueueOutData]) -> List[dict]:
        result = []
        if llm_outputs:
            for q_out in llm_outputs:
                llm_output = q_out.llm_output
                outline_info: OutlineInfo = process_outline_llm_output(llm_output, trace_info=q_out.extra)
                if outline_info:
                    result.append({'err_msg': None, 'data': outline_info})
        return result
