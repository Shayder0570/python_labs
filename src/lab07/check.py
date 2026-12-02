import random

from src.lab07.search import binary_search, linear_search, two_sum_brute, two_sum_fast
from src.lab07.sorting import (bubble_sort, counting_sort, insertion_sort,
                               merge_sort, selection_sort)


TRIALS = 100


def random_list():
    return [random.randint(-100, 100) for _ in range(random.randint(0, 50))]


def check_sorting(fn, trials=100):
    for _ in range(trials):
        nums = random_list()
        original = nums.copy()
        result = fn(nums)
        assert result == sorted(original), f"{fn.__name__}: {original} -> {result}"
        assert nums == original, f"{fn.__name__} изменила {original}"
        assert result is not nums, f"{fn.__name__} вернула исходный список {nums}"


def check_search():
    for _ in range(TRIALS):
        nums = random_list()
        ordered = sorted(nums)
        queries = [random.randint(-100, 100), 101]
        if ordered:
            queries.extend([ordered[0], ordered[-1]])
        for x in queries:
            try:
                expected = nums.index(x)
            except ValueError:
                expected = -1
            assert linear_search(nums, x) == expected, f"Линейный поиск: {nums}, x={x}"

            index = binary_search(ordered, x)
            if expected == -1:
                assert index == -1, f"Число {x} отсутствует в {ordered}"
            else:
                assert 0 <= index < len(ordered) and ordered[index] == x, (ordered, x, index)


def check_two_sum(trials=100):
    for i in range(trials):
        nums = random_list()
        target = random.randint(-200, 200)
        # В каждом втором непустом примере с парой ответ точно есть.
        known_pair = i % 2 == 0 and len(nums) >= 2
        if known_pair:
            target = nums[0] + nums[-1]
        brute = two_sum_brute(nums, target)
        fast = two_sum_fast(nums, target)
        assert (brute is None) == (fast is None), (nums, target, brute, fast)
        if known_pair:
            assert brute is not None, (nums, target)
        for pair in (brute, fast):
            if pair is not None:
                left, right = pair
                assert 0 <= left < right < len(nums), (nums, target, pair)
                assert nums[left] + nums[right] == target, (nums, target, pair)


if __name__ == "__main__":
    random.seed(42)
    sorts = [bubble_sort, insertion_sort, selection_sort, merge_sort]
    for sort in sorts:
        check_sorting(sort, TRIALS)
    check_sorting(lambda nums: counting_sort(nums, -100, 100), TRIALS)
    check_search()
    check_two_sum(TRIALS)
    print(f"OK: {(len(sorts) + 3) * TRIALS} проверок")
