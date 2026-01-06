from service.doc_id_mgmt import DocIdMgmt
from service.queue_consumer import ConsumerThread
from service.queue_producer import QueueProducer

_queue = QueueProducer(maxlen=2)


def default_queue() -> QueueProducer:
    return _queue


consumers = []


def start_consumer(size=1):
    for i in range(size):
        consumer = ConsumerThread(tid=i, producer=_queue)
        consumers.append(consumer)
        consumer.start()


start_consumer()
