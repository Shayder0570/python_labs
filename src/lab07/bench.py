import signal
import random
import timeit
from pathlib import Path

from src.lab04.io_txt_csv import write_csv
from src.lab07.search import binary_search, linear_search, two_sum_brute, two_sum_fast
from src.lab07.sorting import (bubble_sort, counting_sort, insertion_sort,
                               merge_sort, selection_sort)


def measure_sort(func, nums):
    seconds = timeit.timeit(lambda: func(nums), number=1)
    return f"{seconds:.6f}"


def stop_sort(signum, frame):
    raise TimeoutError


def measure_large_sort(func, nums):
    # На macOS и Linux таймер прерывает сортировку через минуту.
    # На Windows функция заканчивает замер целиком.
    if not hasattr(signal, "SIGALRM"):
        return measure_sort(func, nums)
    previous = signal.signal(signal.SIGALRM, stop_sort)
    signal.alarm(60)
    try:
        return measure_sort(func, nums)
    except TimeoutError:
        return ">60"
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, previous)


def bench_sorts(n):
    nums = [random.randint(-n, n) for _ in range(n)]
    rows = []
    slow_sorts = (bubble_sort, insertion_sort, selection_sort)
    for func in (*slow_sorts, merge_sort, sorted):
        if n == 100_000 and func in slow_sorts:
            seconds = measure_large_sort(func, nums)
        else:
            seconds = measure_sort(func, nums)
        rows.append(("sort", n, func.__name__, seconds))
    seconds = timeit.timeit(lambda: counting_sort(nums, -n, n), number=1)
    rows.append(("sort", n, "counting_sort", f"{seconds:.6f}"))
    return rows


def bench_small_range(n):
    nums = [random.randint(0, 9) for _ in range(n)]
    counting = timeit.timeit(lambda: counting_sort(nums, 0, 9), number=1)
    builtin = timeit.timeit(lambda: sorted(nums), number=1)
    return [
        ("range_0_9", n, "counting_sort", f"{counting:.6f}"),
        ("range_0_9", n, "sorted", f"{builtin:.6f}"),
    ]


def find_all(func, nums, queries):
    for x in queries:
        func(nums, x)


def bench_search(n):
    nums = list(range(n))
    random.shuffle(nums)
    queries = [random.randrange(n) for _ in range(10_000)]

    prep = timeit.timeit(lambda: sorted(nums), number=1)
    ordered = sorted(nums)
    linear = timeit.timeit(lambda: find_all(linear_search, nums, queries), number=1)
    binary = timeit.timeit(lambda: find_all(binary_search, ordered, queries), number=1)
    return [
        ("search", n, "prepare_sorted", f"{prep:.6f}"),
        ("search", n, "linear_search", f"{linear:.6f}"),
        ("search", n, "binary_search", f"{binary:.6f}"),
    ]


def bench_two_sum(n):
    nums = random.sample(range(10 * n), n)
    # Два самых больших числа стоят в конце и образуют единственную пару.
    nums[-2:] = [10 * n, 10 * n + 1]
    target = nums[-2] + nums[-1]
    rows = []
    for func in (two_sum_brute, two_sum_fast):
        seconds = timeit.timeit(lambda: func(nums, target), number=1)
        rows.append(("two_sum", n, func.__name__, f"{seconds:.6f}"))
    return rows


if __name__ == "__main__":
    random.seed(42)
    rows = []
    for n in (1_000, 10_000, 100_000):
        rows.extend(bench_sorts(n))
    rows.extend(bench_search(100_000))
    for n in (1_000, 10_000):
        rows.extend(bench_two_sum(n))

    rows.extend(bench_small_range(100_000))
    print(f"{'task':<9} {'n':>7}  {'impl':<16} {'seconds':>10}")
    for task, n, name, seconds in rows:
        print(f"{task:<9} {n:>7}  {name:<16} {seconds:>10}")
    Path("data/lab07").mkdir(parents=True, exist_ok=True)
    write_csv(rows, "data/lab07/bench.csv", ("task", "n", "impl", "seconds"))
