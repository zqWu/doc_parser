from typing import Any

from ext_api.llm_openai.llm_api import LlmAPI
from ext_api.llm_openai.llm_wrapper.llm_utils import call_llm_api_get_str
from logger import get_logger

logger = get_logger(__name__)


class LlmAdapterV1:
    """
    调用的一个模板. 同步调用llm_api.
    """

    def __init__(self, llm_api=LlmAPI(), **kwargs):
        self.llm_api = llm_api
        self.flag_debug = kwargs['flag_debug'] if 'flag_debug' in kwargs else False

    def __call__(self, *args, **kwargs) -> (str, Any):
        """
        :return (err_msg:str, result:Any)
        """
        self.check_kwargs(*args, **kwargs)
        #
        err_msg, llm_input = self.prepare_llm_input(*args, **kwargs)
        if err_msg:
            return err_msg, None

        err_msg, llm_output = call_llm_api_get_str(self.llm_api, llm_input)
        if err_msg:
            return err_msg, None

        err_msg, result = self.process_llm_output(llm_output, *args, **kwargs)
        return err_msg, result

    def check_kwargs(self, *args, **kwargs):
        pass

    def prepare_llm_input(self, *args, **kwargs) -> (str, Any):
        """处理得到 llm input文本
        :return (err_msg:str, result:Any)
        """
        raise 'TODO'

    def process_llm_output(self, llm_output: str, *args, **kwargs) -> (str, Any):
        """处理 llm 输出
        :param llm_output:
        :return (err_msg:str, result:Any)
        """
        raise 'TODO'
