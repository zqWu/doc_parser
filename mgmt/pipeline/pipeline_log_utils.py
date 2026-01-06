from typing import List

from file_group.data_model import PipelineLog, TaskLog, LogType


def _success_pipeline_log(pipeline_log: PipelineLog):
    """ 分离出所有成功日志line """
    if pipeline_log is None:
        return None
    log_lines = pipeline_log.lines
    if log_lines is None or len(log_lines) == 0:
        return None
    success_lines = [e for e in log_lines if e.success]
    return PipelineLog(pipeline_log.delimiter, success_lines)


def _next_task_idx(tasks: List, success_log_line: List[TaskLog]):
    next_task_idx, next_log_idx = 0, 0
    last_success_task_type_log_idx = 0

    while True:
        if len(success_log_line) - 1 < next_log_idx:
            break
        # 跳过 page_type_log
        task_log = success_log_line[next_log_idx]
        if task_log.log_type == LogType.page_type:
            next_log_idx += 1
            continue

        if len(tasks) - 1 < next_task_idx:
            break
        # 如果 log与 task 对上了, 则各自指向下一条
        task_class = tasks[next_task_idx]
        if task_class.__name__ == task_log.task_name:
            last_success_task_type_log_idx = next_log_idx
            next_log_idx += 1
            next_task_idx += 1
        else:
            # 如果 log与 task 未对上, log指向下一条
            last_success_task_type_log_idx = next_log_idx
            next_log_idx += 1

    if next_task_idx == len(tasks):
        next_task_idx = 0

    return next_task_idx, last_success_task_type_log_idx + 1


def find_next_task_and_skip_page(tasks: List, pipeline_log: PipelineLog):
    """查找下一个需要处理的 task idx, 以及 该 继续的 page_num
    :return (idx, []) = (要继续的第一个 task的 idx, 以及skip_page)
    """
    skip_page_num = []
    success_log = _success_pipeline_log(pipeline_log)

    if success_log is None:
        return 0, skip_page_num

    next_task_idx, next_log_idx = _next_task_idx(tasks, success_log.lines)
    if next_task_idx != 0:
        task_name = tasks[next_task_idx].__name__
        for idx in range(next_log_idx, len(success_log.lines)):
            task_log = success_log.lines[idx]
            if (task_log.log_type == LogType.page_type) and (task_log.task_name == task_name):
                skip_page_num.append(task_log.page_num)

    return next_task_idx, skip_page_num
