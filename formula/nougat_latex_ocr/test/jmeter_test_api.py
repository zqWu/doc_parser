import asyncio
import aiohttp
import time
from loguru import logger

async def make_request(session, url, image_data):
    start_time = time.time()  # 记录请求开始时间
    files = {'image': image_data}

    async with session.post(url, data=files) as response:
        end_time = time.time()  # 记录请求结束时间
        responses_json = await response.json()
        spend_time = end_time - start_time  # 计算请求耗时
        logger.info(f"Request completed in {spend_time:.2f} seconds")
        return responses_json

async def main():
    url = "http://172.16.200.10:22007/api/formula/"  # 服务器的公式识别接口
    # MAX_CONCURRENT_REQUESTS = 10    # 后端接口设置的最大并发数
    concurrency = 10  # 并发请求数量

    # if concurrency > MAX_CONCURRENT_REQUESTS:
    #     logger.info(f"Concurrent requests {concurrency} exceeded the limit {MAX_CONCURRENT_REQUESTS}, adjusting to {MAX_CONCURRENT_REQUESTS}.")
    #     concurrency = MAX_CONCURRENT_REQUESTS

    """
    使用aiohttp库进行异步HTTP请求，同时发送多个请求以测试并发性能
    """
    async with aiohttp.ClientSession() as session:
        # 从文件读取图片数据
        with open('examples/01.png', 'rb') as f:
            image_data = f.read()

        # 创建一个包含concurrency个make_request异步任务的列表
        # 设置并发请求的数量(压测)
        # 使用异步方式创建一系列任务，这些任务将并行执行make_request函数
        # concurrency指定同时进行的任务数量，每个任务使用提供的session、url和image_data作为参数
        tasks = [asyncio.create_task(make_request(session, url, image_data)) for _ in range(concurrency)]

        # 等待所有任务完成：这个操作会阻塞当前的异步代码，直到所有的tasks完成
        # 返回值是一个包含已完成和未完成任务的元组
        done, pending = await asyncio.wait(tasks)

        # 打印所有响应结果
        for response in done:
            result = response.result()
            if 'formula' in result:  # 检查是否存在 formula 字段
                print(result['formula'])  # 如果存在，打印 formula 的值
            else:
                print("Request timeout")


if __name__ == '__main__':
    start_time = time.time()
    asyncio.run(main())
    logger.info(f"Total completed in {time.time() - start_time:.2f} seconds")