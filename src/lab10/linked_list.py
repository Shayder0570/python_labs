class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


def ll_prepend(head, value):
    return Node(value, head)


def ll_from_list(values):
    head = None
    for value in reversed(values):
        head = ll_prepend(head, value)
    return head


def ll_to_list(head):
    values = []
    current = head
    while current is not None:
        values.append(current.value)
        current = current.next
    return values


def ll_length(head):
    count = 0
    current = head
    while current is not None:
        count += 1
        current = current.next
    return count


def ll_append(head, value):
    if head is None:
        return Node(value)
    current = head
    while current.next is not None:
        current = current.next
    current.next = Node(value)
    return head


def ll_insert(head, idx: int, value):
    if idx < 0:
        raise IndexError("Индекс за границами списка")
    if idx == 0:
        return ll_prepend(head, value)

    previous = head
    for _ in range(idx - 1):
        if previous is None:
            break
        previous = previous.next
    if previous is None:
        raise IndexError("Индекс за границами списка")
    previous.next = Node(value, previous.next)
    return head


def ll_remove(head, value):
    previous = None
    current = head
    while current is not None:
        if current.value == value:
            if previous is None:
                return current.next
            previous.next = current.next
            return head
        previous = current
        current = current.next
    raise ValueError("Такого значения в списке нет")


def ll_reverse(head):
    previous = None
    current = head
    while current is not None:
        following = current.next
        current.next = previous
        previous = current
        current = following
    return previous


def ll_repr(head):
    parts = [f"[{value}]" for value in ll_to_list(head)]
    parts.append("None")
    return " -> ".join(parts)


def ll_middle(head):
    slow = fast = head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
    return slow


def ll_has_cycle(head):
    slow = fast = head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            return True
    return False


class DoublyNode:
    def __init__(self, value, prev=None, next=None):
        self.value = value
        self.prev = prev
        self.next = next


def dll_from_list(values):
    head = None
    for value in reversed(values):
        node = DoublyNode(value, next=head)
        if head is not None:
            head.prev = node
        head = node
    return head


def dll_append(head, value):
    if head is None:
        return DoublyNode(value)
    current = head
    while current.next is not None:
        current = current.next
    current.next = DoublyNode(value, prev=current)
    return head


def dll_repr(head):
    if head is None:
        return "None"
    parts = []
    current = head
    while current is not None:
        parts.append(f"[{current.value}]")
        current = current.next
    return "None <- " + " <-> ".join(parts) + " -> None"
