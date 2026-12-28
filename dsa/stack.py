class Stack:
    """LIFO stack implemented with linked nodes."""
    class _Node:
        def __init__(self, value):
            self.value = value
            self.next = None

    def __init__(self):
        self.top_node = None
        self.size = 0

    def push(self, value):
        node = self._Node(value)
        node.next = self.top_node
        self.top_node = node
        self.size += 1

    def pop(self):
        if self.top_node is None:
            return None
        value = self.top_node.value
        self.top_node = self.top_node.next
        self.size -= 1
        return value

    def peek(self):
        return None if self.top_node is None else self.top_node.value

    def is_empty(self):
        return self.size == 0

    def __len__(self):
        return self.size
