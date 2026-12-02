def bubble_sort(nums) -> list:
    """Новый отсортированный список. O(n**2), на упорядоченном O(n)."""
    result = list(nums)
    for end in range(len(result) - 1, 0, -1):
        swapped = False
        for i in range(end):
            if result[i] > result[i + 1]:
                result[i], result[i + 1] = result[i + 1], result[i]
                swapped = True
        if not swapped:
            break
    return result


def insertion_sort(nums) -> list:
    """Новый отсортированный список. O(n**2), на упорядоченном O(n)."""
    result = list(nums)
    for i in range(1, len(result)):
        value = result[i]
        j = i - 1
        while j >= 0 and result[j] > value:
            result[j + 1] = result[j]
            j -= 1
        result[j + 1] = value
    return result


def selection_sort(nums) -> list:
    """Новый отсортированный список. O(n**2) на любых данных."""
    result = list(nums)
    for i in range(len(result) - 1):
        smallest = i
        for j in range(i + 1, len(result)):
            if result[j] < result[smallest]:
                smallest = j
        result[i], result[smallest] = result[smallest], result[i]
    return result


def merge_sort(nums):
    a = nums.copy()
    width = 1
    while width < len(a):
        merged = []
        for start in range(0, len(a), 2 * width):
            left = a[start:start + width]
            right = a[start + width:start + 2 * width]
            i = j = 0
            while i < len(left) and j < len(right):
                if left[i] <= right[j]:
                    merged.append(left[i])
                    i += 1
                else:
                    merged.append(right[j])
                    j += 1
            merged.extend(left[i:])
            merged.extend(right[j:])
        a = merged
        width *= 2
    return a


def counting_sort(nums, lo, hi):
    counts = [0] * (hi - lo + 1)
    for value in nums:
        if not lo <= value <= hi:
            raise ValueError(f"{value} выходит за границы от {lo} до {hi}")
        counts[value - lo] += 1
    result = []
    for i, count in enumerate(counts):
        result.extend([i + lo] * count)
    return result
