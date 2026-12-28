class Queue:
    """FIFO queue implemented with linked nodes."""
    class _Node:
        def __init__(self, value):
            self.value = value
            self.next = None

    def __init__(self):
        self.front_node = None
        self.rear_node = None
        self.size = 0

    def enqueue(self, value):
        node = self._Node(value)
        if self.rear_node is None:
            self.front_node = self.rear_node = node
        else:
            self.rear_node.next = node
            self.rear_node = node
        self.size += 1

    def dequeue(self):
        if self.front_node is None:
            return None
        value = self.front_node.value
        self.front_node = self.front_node.next
        if self.front_node is None:
            self.rear_node = None
        self.size -= 1
        return value

    def peek(self):
        return None if self.front_node is None else self.front_node.value

    def is_empty(self):
        return self.size == 0

    def __len__(self):
        return self.size
