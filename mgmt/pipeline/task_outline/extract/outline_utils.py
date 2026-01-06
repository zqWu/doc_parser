import json
from collections import namedtuple
from json import JSONDecodeError
from typing import Optional

from ext_api.llm_openai.llm_wrapper.llm_utils import llm_output_json_preprocess
from file_group.data_model import OutlineType, OutlineInfo, BboxElement, PageInfo
from logger import get_logger
from pipeline.data_model import BboxLabel

logger = get_logger(__name__)

TraceInfo = namedtuple('TraceInfo', 'page_num ele_id ele_seq src_content')

# 潜在包含 【章节】的 labels
_labels_has_outline = [
    BboxLabel.Title.value,
    BboxLabel.SectionHeader.value,
    BboxLabel.PageHeader.value,  # 注, 在书本中, page header 可能是章节
]


def element_may_have_outline(ele: BboxElement):
    """判断 element是否可能包含 大纲信息 """
    return (ele
            and not ele.ignore
            and ele.label in _labels_has_outline
            and ele.content
            )


def process_outline_llm_output(llm_output: str, trace_info: TraceInfo) -> Optional[OutlineInfo]:
    if not llm_output:
        return None

    llm_output = llm_output_json_preprocess(llm_output)

    check_fields_1 = ['outline_type', 'outline_seq', 'outline_name']
    accept_outline_type = [OutlineType.chapter, OutlineType.section, OutlineType.appendix]
    try:
        the_dict = json.loads(llm_output)
        for _key in check_fields_1:
            if _key not in the_dict:
                raise ValueError(f'llm回答不符合要求, 缺少字段{_key}')

        outline_type = OutlineType.from_str(the_dict['outline_type'])
        # llm回答合法性校验通过
        if outline_type and outline_type in accept_outline_type:
            if the_dict['outline_seq'] and the_dict['outline_name']:
                return OutlineInfo(
                    outline_type=outline_type,
                    outline_seq=the_dict['outline_seq'],
                    outline_name=the_dict['outline_name'],
                    #
                    trace_page_num=trace_info.page_num,
                    trace_element_id=trace_info.ele_id,
                    trace_element_seq=trace_info.ele_seq,
                    trace_source_content=trace_info.src_content,
                )
    except JSONDecodeError as ex:
        logger.warn(f'llm 结果不符合要求的json, [{llm_output}], {ex}')


outline_prompt_template = """
你是一个页面布局分析助手.需要对页面进行分析.
根据一段文本, 以及它在页面中的位置,判断是否【章节标题】。如果是, 则提取是 章节编号, 章节标题内容.
你的输出要求如下:

1. 返回的文本必须是可以解析的json. 不能包含其他任何东西, 也不是代码.

2. json 包含字段如下:
- outline_type: string. 取值范围=章,小节,附录,其他
- outline_seq: string, 章节附录序号.
- outline_name: string, 章节附录名.

3. 如果是章节, 都包含很典型的模式, 如
- 模式1: 第 N 章, 如 第三章
- 模式2: 第 N 节, 如 第2.2节
- 模式3： 3.4 小节名, 如 3.2.1 细节描述
- 模式4： 附录 N, 如 附录I 证书格式


4. 下面是一些例子, 给定输入, 和正确的回答

例:
输入: MSA2020年第18号公告
输出: {"outline_type":"其他", "outline_seq": "", "outline_name": "" }

例:
输入: 第一章 通则（2020）
输出: {"outline_type":"章", "outline_seq": "1", "outline_name": "通则（2020）" }

例:
输入: 第 3 节 现场检验
回答: {"outline_type":"小节", "outline_seq": "3", "outline_name": "现场检验" }

例:
输入: 3.8 厂房和仓库的层数、面积和平面布置
回答: {"outline_type":"小节", "outline_seq": "3.8", "outline_name": "厂房和仓库的层数、面积和平面布置" }

例:
输入: 附录1 公务船安全与环保证书格式
回答: {"outline_type":"附录", "outline_seq": "1", "outline_name": "公务船安全与环保证书格式" }

例:
输入: 2.2.2证书
回答: {"outline_type":"小节", "outline_seq": "2.2.2", "outline_name": "证书" }

输入: cd /data/home
回答: {"outline_type":"其他", "outline_seq": "", "outline_name": ""}

例:
输入: 这个是第四章第五节,高层建筑规范
回答: {"outline_type":"其他", "outline_seq": "", "outline_name": ""}

例:
输入: 第 2 章   智 能 航 行
回答: {"outline_type":"章", "outline_seq": "2", "outline_name": "智能航行" }

例:
输入: 4 术语、符号
回答: {"outline_type":"章", "outline_seq": "4", "outline_name": "术语、符号" }

例:
输入: 附件1：船舶免除附页格式（GZS/MC)
回答: {"outline_type":"附录", "outline_seq": "1", "outline_name": "船舶免除附页格式（GZS/MC)" }


4. 要求: 上面的回答都是符合要求的json格式.你也要以同样的格式进行回答.
返回结构必须是json, 并且不包含其他任何东西, 不是代码, 不需要用```json```包住

问题输入: `__place_holder__`.
"""
