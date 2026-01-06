from typing import List, Any

from ext_api.llm_openai.llm_api import LlmAPI
from ext_api.llm_openai.llm_wrapper.llm_adapter_worker import (QueueInData,
                                                               QueueOutData,
                                                               WorkerManager)


class LlmAdapterV2:
    _worker_num = 2
    """
    调用的一个模板. 同步调用llm_api. 支持并发
    """

    def __init__(self, llm_api=LlmAPI(), **kwargs):
        self.llm_api = llm_api
        worker_num = kwargs['worker_num'] if 'worker_num' in kwargs else LlmAdapterV2._worker_num
        self.work_manager = WorkerManager(worker_num, llm_api)

    def __call__(self, *args, **kwargs) -> List[dict]:
        """
        :return [(err_msg:str, result:Any)]
        """
        self.check_kwargs(*args, **kwargs)
        #
        llm_inputs: List[QueueInData] = self.prepare_llm_inputs(*args, **kwargs)
        if not llm_inputs:
            return []
        llm_inputs = [e for e in llm_inputs if e.llm_input]  # 过滤 '' & None
        llm_outputs: List[QueueOutData] = self.work_manager.process(llm_inputs)
        return self.process_llm_outputs(llm_outputs)

    def check_kwargs(self, *args, **kwargs):
        pass

    def prepare_llm_inputs(self, *args, **kwargs) -> List[QueueInData]:
        """处理得到 llm input文本"""
        raise 'TODO'

    def process_llm_outputs(self, llm_outputs: List[QueueOutData]) -> List[dict]:
        """处理 llm 输出
        :param llm_outputs:
        :return [{err_msg:str, data:Any}]
        """
        raise 'TODO'
