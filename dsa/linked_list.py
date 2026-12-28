class Node:
    def __init__(self, data):
        self.data = data
        self.next = None


class LinkedList:
    """Singly linked list used to manage active item records."""
    def __init__(self):
        self.head = None
        self.size = 0

    def append(self, data):
        node = Node(data)
        if self.head is None:
            self.head = node
        else:
            current = self.head
            while current.next:
                current = current.next
            current.next = node
        self.size += 1

    def find(self, item_id):
        current = self.head
        while current:
            if current.data["id"] == item_id:
                return current.data
            current = current.next
        return None

    def update(self, item_id, new_data):
        current = self.head
        while current:
            if current.data["id"] == item_id:
                current.data = new_data
                return True
            current = current.next
        return False

    def delete(self, item_id):
        previous = None
        current = self.head
        while current:
            if current.data["id"] == item_id:
                if previous is None:
                    self.head = current.next
                else:
                    previous.next = current.next
                self.size -= 1
                return current.data
            previous, current = current, current.next
        return None

    def to_list(self):
        result = []
        current = self.head
        while current:
            result.append(current.data)
            current = current.next
        return result

    def __len__(self):
        return self.size
