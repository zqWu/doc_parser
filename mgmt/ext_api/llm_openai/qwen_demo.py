import openai
import os

os.environ["OPENAI_API_KEY"] = "sk-YZYSy3yOGuWzVGwi4555E869E22247Be93D5E7199d33A60c"
os.environ["OPENAI_API_BASE"] = "http://fastagi.deepexi.com/v1"

openai.api_key = os.getenv('OPENAI_API_KEY')
openai.api_base = os.getenv('OPENAI_API_BASE')


# print(f"api_key={openai.api_key}， api_base={openai.api_base}")


def get_completion(prompt, model='deepexi-chat'):
    messages = [{'role': 'user', 'content': prompt}]
    response = openai.ChatCompletion.create(
        model=model,
        messages=messages,
        temperature=0,
    )
    return response.choices[0].message['content']


if '__main__' == __name__:
    response = get_completion('介绍一下自己')
    print(response)
