"""Parallel execution: independent analyses of the same transcript run concurrently."""

import time
from concurrent.futures import ThreadPoolExecutor

from common import tools


def _slow(func, delay):
    """Wrap a task with a simulated delay (e.g. a slow service call)."""

    def wrapper(record):
        time.sleep(delay)
        return func(record)

    return wrapper


def run_parallel(record: dict, delays=(0.5, 0.4, 0.3)) -> dict:
    tasks = {
        "completed_courses": _slow(tools.identify_completed_courses, delays[0]),
        "completed_credits": _slow(tools.calculate_completed_credits, delays[1]),
        "failed_or_withdrawn": _slow(tools.identify_failed_or_withdrawn, delays[2]),
    }

    started = time.perf_counter()
    with ThreadPoolExecutor(max_workers=len(tasks)) as pool:
        futures = {name: pool.submit(task, record) for name, task in tasks.items()}
        results = {name: future.result() for name, future in futures.items()}  # combine after all finish
    parallel_time = time.perf_counter() - started

    return {
        "results": results,
        "parallel_seconds": round(parallel_time, 2),
        "sequential_estimate_seconds": round(sum(delays), 2),  # Ts = sum of task times
        "ideal_parallel_seconds": max(delays),  # Tp = max of task times
    }
