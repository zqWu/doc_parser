from ext_api.llm_openai.llm_api import LlmAPI


def llm_output_json_preprocess(llm_output: str) -> str:
    """
    case: ```json {这里json} ```
    case: `{这里json}`
    case: ``{这里json}``
    处理方法, 提取 { } 中的内容
    """
    first_bracket_idx = llm_output.find('{')
    last_bracket_idx = llm_output.rfind('}')
    if first_bracket_idx == -1 or last_bracket_idx == -1:
        return ''

    if first_bracket_idx > 0 and last_bracket_idx > 0 and (first_bracket_idx < last_bracket_idx):
        llm_output = llm_output[first_bracket_idx:last_bracket_idx + 1]

    llm_output = llm_output.strip()
    return llm_output


def call_llm_api_get_str(llm_api: LlmAPI, llm_input: str) -> (str, str):
    """
    :param llm_api:
    :param llm_input:
    :return: (err_msg, llm_output)
    """
    err_msg, llm_output = None, None
    try:
        llm_output = llm_api.get_completion(llm_input)
    except Exception as ex:
        err_msg = f'llm API 调用失败, {ex}'
    return err_msg, llm_output
