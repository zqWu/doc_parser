import json
from typing import Any

from ext_api.llm_openai.llm_wrapper.llm_adapter_v1 import LlmAdapterV1
from ext_api.llm_openai.llm_wrapper.llm_utils import llm_output_json_preprocess
from logger import get_logger

logger = get_logger(__name__)


class LlmAdapterMergeV1(LlmAdapterV1):
    """ 判断句子是否完整 """

    def __init__(self, **kwargs):
        """
        需要传递的 kwargs
        kwargs['flag_debug']
        """
        super().__init__(**kwargs)

    def __call__(self, *args, **kwargs) -> (str, Any):
        """
        需要传递的 kwargs
        kwargs['sentence_1']
        kwargs['sentence_1_page_num']
        kwargs['sentence_2']
        """
        # 校验
        required_fields = [
            'sentence_1',
            'sentence_1_page_num',
            'sentence_2',
        ]
        for a_key in required_fields:
            if a_key not in kwargs:
                raise ValueError(f'kwargs 必须包含{a_key}')

        return super().__call__(*args, **kwargs)

    def prepare_llm_input(self, *args, **kwargs) -> (str, Any):
        sentence_1 = kwargs['sentence_1']
        sentence_2 = kwargs['sentence_2']
        llm_input = merge_text_prompt_template.replace('sentence_1', sentence_1)
        llm_input = llm_input.replace('sentence_2', sentence_2)
        return None, llm_input

    def process_llm_output(self, llm_output: str, *args, **kwargs) -> (str, Any):
        """:return 是否合并 """
        llm_output = llm_output_json_preprocess(llm_output)
        if self.flag_debug:
            sentence_1 = kwargs['sentence_1']
            sentence_1_page_num = kwargs['sentence_1_page_num']
            sentence_2 = kwargs['sentence_2']
            logger.debug(f"""
==================================
sentence_1_page_num=[{sentence_1_page_num}]
sentence_1=[{sentence_1}]
sentence_2=[{sentence_2}]
{llm_output}
""")
        check_fields_1 = ['complete_sentence', 'is_following', ]
        try:
            the_dict = json.loads(llm_output)
            for _key in check_fields_1:
                if _key not in the_dict:
                    raise ValueError(f'llm回答不符合要求, 缺少字段{_key}')
            complete_sentence = the_dict['complete_sentence'] == "True"
            is_following = the_dict['is_following'] == "True"
            # 判断是否能够合并
            if (not complete_sentence) and is_following:
                return None, True
            # if complete_sentence and is_following:
            #     # llm: 完整句子, 是后继
            #     raise ValueError('TODO')
            # if (not complete_sentence) and (not is_following):
            #     # llm: 非完整句子, 不是后续
            #     raise ValueError('TODO')
            return None, False
        except Exception as ex:
            logger.error(f'error parse llm_output =[{llm_output}]', ex)
            return str(ex), False


merge_text_prompt_template = """
你是一个句法专家, 给你2个句子(句子1, 句子2)现在需要根据以下句子做判断:
1. 句子1是否为完整的句子.
2. 句子2是否是句子1的后续. 如果是后续, 则句子1+句子2是一个完整的句子.
注: 句子末尾是标志句子结束的标点符号, 如句号、感叹号、疑问号、省略号, 则是完整的句子。
注: 如果句1的句末不是标点符号, 且句1加上句2语义很通顺, 则认为句1不是完整句子.

对回答结果格式的要求:
1. 返回结果需要以json的形式返回: {"complete_sentence":"True", "is_following": "False"}
2. 不需要返回原因, 不需要json之外的任何数据

以下是一些例子:

例:
句子1: ```LoRA 与 Transformer 的结合也很简单，仅在 QKV Attention 的计算中增加一个旁路。```
句子2: ```可以看到 LORA 相比其它微调方法，可训练参数最少，但是整体上效果最好。```
返回: {"complete_sentence":"True", "is_following": "False"}
解释: 句子1最后是个句号, 因此句子1是完整的句子. 不需要后续句子.

例:
句子1: ```随着 ChatGPT的爆火，很多机构都开源了自己的大模型，比如清华的 ChatGLM-6B/ChatGLM-10B/ChatGLM-130B，```
句子2: ```HuggingFace 的 BLOOM-176B。```
返回: {"complete_sentence":"False", "is_following": "True"}
解释: 句子1最后是个逗号, 因此句子1是不完整的句子. 句子1和句子2合并之后能够得到一个完整句子.

例:
句子1: ```对于设置操作限制的公务船，应当在其法定证书中予以载明操作限制。操作限```
句子2: ```制包括但不限于：```
返回: {"complete_sentence":"False", "is_following": "True"}
解释: 句子1末尾没有标点. 而且 句1最后一个字【限】与句2第一个字【制】组成一个词语。

根据上面回答:
句子1: ```sentence_1```
句子2: ```sentence_2```
"""
