import random
import time
from threading import Thread

from logger import get_logger
from pipeline import Pipeline
from service.queue_producer import QueueProducer

logger = get_logger(__name__)


class ConsumerThread(Thread):
    """多线程消费"""

    def __init__(self, tid: int, producer: QueueProducer):
        super().__init__(daemon=True)
        self.tid = tid
        self.producer = producer

    def run(self):
        logger.info(f'{self.tid} start')
        while True:
            pipeline: Pipeline = self.producer.pop()
            if pipeline is None:
                time.sleep(random.randint(1, 2))
                continue
            fg = pipeline.file_group
            logger.info(f'start_pipeline, tid={self.tid}, doc_id={fg.meta.doc_id}')
            QueueProducer.register_in_progress(fg.meta.doc_id)  # 加入 in_process
            try:
                pipeline()
            except Exception as ex:
                logger.warn(f'处理 doc_id={fg.meta.doc_id} 出了异常', ex)
            QueueProducer.inform_process_end(fg.meta.doc_id)  # 从 in_process中取出
            logger.info(f'end_pipeline, tid={self.tid}, doc_id={fg.meta.doc_id}')


if __name__ == '__main__':
    t1 = ConsumerThread(tid=1, producer=QueueProducer(maxlen=2))
    t1.start()
    while True:
        pass
