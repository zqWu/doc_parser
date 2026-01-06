import asyncio
import collections
import os
import threading

from .predictor import Predictor

busy_pool_lock = threading.Lock()
idle_pool_lock = threading.Lock()


class PredictorPool:
    """当前版本的Pool只能使用一个 device, 真正并行需要 multi process才行"""

    def __init__(self, pool_size: int = None):
        """
        pool_size: 初始 inference有多少个
        缺省, 根据 os.environ['']
        cpu时: 1个
        gpu时: N个gpu就 N个
        """
        self.pool_size = pool_size
        self.busy_pool = set()
        self.idle_pool = collections.deque(maxlen=pool_size)

        if 'CUDA_VISIBLE_DEVICES' in os.environ:
            cuda_ids = os.environ['CUDA_VISIBLE_DEVICES'].split(',')
            cuda_ids = [item.strip() for item in cuda_ids]
            cuda_ids = [cuda_ids[0]]  # 当前版本的Pool只能使用一个 device
            if pool_size is None:
                pool_size = len(cuda_ids)

            for i in range(pool_size):
                cuda_idx = i % len(cuda_ids)
                self.idle_pool.append(Predictor(seq_id=i + 1, cuda_id=cuda_ids[cuda_idx]))
            pass
        else:  # cpu版本
            if pool_size is None:
                pool_size = 1
            for i in range(pool_size):
                self.idle_pool.append(Predictor(seq_id=i + 1, cuda_id=None))

    def get_info(self):
        busy = []
        idle = []
        for predictor in self.busy_pool:
            busy.append(predictor.get_info())
        for predictor in self.idle_pool:
            idle.append(predictor.get_info())
        return {
            'pool_size': self.pool_size,
            'busy': busy,
            'idle': idle,
        }

    async def require_predictor(self) -> Predictor:
        """ 请求一个 predictor, 即使用模型进行推理 """
        while True:
            with idle_pool_lock:
                if len(self.idle_pool) == 0:
                    await asyncio.sleep(1)
                else:
                    predictor = self.idle_pool.pop()
                    self.busy_pool.add(predictor)
                    return predictor

    def release_predictor(self, predictor) -> None:
        """ 释放一个 predictor """
        with busy_pool_lock:
            if predictor in self.busy_pool:
                self.busy_pool.remove(predictor)
                self.idle_pool.append(predictor)
            else:
                raise f'bug: try to release a predictor not in busy_pool'


def test_gpu_enough():
    os.environ['CUDA_VISIBLE_DEVICES'] = '5, 6, 7'
    pool = PredictorPool(pool_size=2)
    print(pool.get_info())


def test_gpu_insufficient():
    os.environ['CUDA_VISIBLE_DEVICES'] = '5'
    pool = PredictorPool(pool_size=2)
    print(pool.get_info())


def test_cpu():
    if 'CUDA_VISIBLE_DEVICES' in os.environ:
        del os.environ['CUDA_VISIBLE_DEVICES']
    pool = PredictorPool(pool_size=2)
    print(pool.get_info())
