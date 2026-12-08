import timeit
from collections import deque
from pathlib import Path

from src.lab04.io_txt_csv import write_csv
from src.lab10.linked_list import ll_prepend


def bench_queue(n):
    values = list(range(n))
    queue = deque(values)
    list_time = timeit.timeit(lambda: values.pop(0), number=n)
    deque_time = timeit.timeit(lambda: queue.popleft(), number=n)
    return list_time, deque_time


def bench_prepend(n):
    list_time = timeit.timeit("values.insert(0, 1)", setup="values = []", number=n)
    linked_time = timeit.timeit(
        "head = ll_prepend(head, 1)", setup="head = None", number=n,
        globals={"ll_prepend": ll_prepend},
    )
    return list_time, linked_time


def main():
    rows = []
    print(f"{'Операция':<17} {'n':>7} {'list, с':>10} {'deque/ll, с':>12} {'Отношение':>10}")
    for n in (10_000, 100_000):
        for name, measure in [("Удаление слева", bench_queue), ("Вставка в начало", bench_prepend)]:
            list_time, other_time = measure(n)
            ratio = list_time / other_time
            print(f"{name:<17} {n:>7} {list_time:>10.6f} {other_time:>12.6f} {ratio:>10.2f}")
            rows.append((name, n, f"{list_time:.6f}", f"{other_time:.6f}", f"{ratio:.2f}"))

    path = Path("data/lab10/bench.csv")
    path.parent.mkdir(parents=True, exist_ok=True)
    write_csv(rows, path, ("operation", "n", "list_s", "deque_or_ll_s", "ratio"))


if __name__ == "__main__":
    main()
