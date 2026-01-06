import threading
from typing import Optional

from logger import get_logger
from pipeline import Pipeline

logger = get_logger(__name__)

shared_lock = threading.Lock()


class QueueProducer:
    shared_queue = None  # 等待处理的
    in_processing = set()  # 正在处理的

    def __init__(self, maxlen):
        if QueueProducer.shared_queue is None:
            QueueProducer.shared_queue = []
        self.queue = QueueProducer.shared_queue
        self.maxlen = maxlen
        self.lock = shared_lock

    def __len__(self):
        return len(QueueProducer.shared_queue)

    def put(self, pipeline: Pipeline) -> Optional[str]:
        """
        :param pipeline:
        :return: str err_msg. 未出错=None
        """
        with shared_lock:
            if len(self.queue) >= self.maxlen:
                return "Queue is full, can't put data"
            else:
                # add 之前, 需要确认是否有重复任务
                for ele in self.queue:
                    if ele == pipeline:
                        return 'already has same pipeline'
                self.queue.append(pipeline)

    def pop(self) -> Optional[Pipeline]:
        with self.lock:
            if len(self.queue) > 0:
                return self.queue.pop(0)  # head
            else:
                return None

    @staticmethod
    def register_in_progress(doc_id: str):
        QueueProducer.in_processing.add(doc_id)

    @staticmethod
    def inform_process_end(doc_id: str):
        QueueProducer.in_processing.remove(doc_id)

    @staticmethod
    def is_in_progress(doc_id: str):
        return doc_id in QueueProducer.in_processing
