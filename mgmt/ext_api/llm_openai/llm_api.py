import openai
import os

os.environ["OPENAI_API_KEY"] = "sk-xxx"
os.environ["OPENAI_API_BASE"] = "http://xxx.xxx.com/v1"

openai.api_key = os.getenv('OPENAI_API_KEY')
openai.api_base = os.getenv('OPENAI_API_BASE')


class LlmAPI:

    def __init__(self):
        pass

    def get_completion(self, prompt, model='deepexi-chat') -> str:
        messages = [{'role': 'user', 'content': prompt}]
        response = openai.ChatCompletion.create(
            model=model,
            messages=messages,
            temperature=0,
        )
        return response.choices[0].message['content']
