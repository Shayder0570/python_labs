from collections import deque


def stack_push(st: list, item) -> None:
    st.append(item)


def stack_pop(st: list):
    if not st:
        raise IndexError("Стек пуст")
    return st.pop()


def stack_peek(st: list):
    if st:
        return st[-1]
    return None


def stack_is_empty(st: list) -> bool:
    return not st


def queue_enqueue(q: deque, item) -> None:
    q.append(item)


def queue_dequeue(q: deque):
    if not q:
        raise IndexError("Очередь пуста")
    return q.popleft()


def queue_peek(q: deque):
    if q:
        return q[0]
    return None


def queue_is_empty(q: deque) -> bool:
    return not q


def is_balanced(s: str) -> bool:
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for symbol in s:
        if symbol in "([{":
            stack_push(stack, symbol)
        elif symbol in pairs:
            if stack_is_empty(stack) or stack_pop(stack) != pairs[symbol]:
                return False
    return stack_is_empty(stack)


def rpn(expr: str) -> float:
    stack = []
    for token in expr.split():
        if token not in ("+", "-", "*", "/"):
            stack_push(stack, float(token))
            continue
        if len(stack) < 2:
            raise ValueError("Для операции нужны два числа")
        right = stack_pop(stack)
        left = stack_pop(stack)
        if token == "+":
            result = left + right
        elif token == "-":
            result = left - right
        elif token == "*":
            result = left * right
        else:
            result = left / right
        stack_push(stack, result)
    if len(stack) != 1:
        raise ValueError("В конце вычисления должно остаться одно число")
    return stack_pop(stack)
