import multiprocessing as mp
import time
from dataclasses import dataclass
from multiprocessing import Process
from multiprocessing import Queue
from typing import List, Any

from ext_api.llm_openai.llm_api import LlmAPI
from ext_api.llm_openai.llm_wrapper.llm_utils import call_llm_api_get_str
from logger import get_logger

logger = get_logger(__name__)


@dataclass
class QueueInData:
    llm_input: str
    extra: Any


@dataclass
class QueueOutData:
    llm_input: str
    extra: Any
    #
    llm_output: str
    err_msg: str


class WorkerManager:
    """ 并行执行器 """
    retrieve_sleep_time = 2

    def __init__(self, worker_num=2, llm_api: LlmAPI = LlmAPI()):
        self.worker_num = worker_num
        self.queue_in: Queue = mp.Queue()
        self.queue_out: Queue = mp.Queue()

        for i in range(self.worker_num):
            args = (i, self.queue_in, self.queue_out, llm_api)
            p = Process(target=worker_effort, args=args)
            p.start()

    def process(self, llm_inputs: List[QueueInData]) -> List[QueueOutData]:
        for idx, data_in in enumerate(llm_inputs):
            self.queue_in.put(data_in)

        # retrieve
        results: List[QueueOutData] = []
        while len(results) < len(llm_inputs):
            result: QueueOutData = self.queue_out.get(block=True)
            results.append(result)
        return results


def worker_effort(seq: int, queue_in: Queue, queue_out: Queue, llm_api: LlmAPI):
    """运行在其他进程中, 从 queue_in 读取输入, 处理, 结果放到 queue_out"""
    while True:
        # wait for queue has element to process
        data_in: QueueInData = queue_in.get()
        if data_in is not None:
            logger.info(f'worker {seq} process page={data_in.extra}')
            err_msg, llm_output = call_llm_api_get_str(llm_api, data_in.llm_input)
            data_out = QueueOutData(data_in.llm_input,
                                    data_in.extra,
                                    llm_output,
                                    err_msg)
            queue_out.put(data_out)
        else:
            logger.info(f'worker {seq}: queue is empty')
            time.sleep(2)
