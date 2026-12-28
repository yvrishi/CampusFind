class HashTable:
    """Separate-chaining hash table. Keys are normalized strings."""
    def __init__(self, capacity=101):
        self.capacity = capacity
        self.buckets = [[] for _ in range(capacity)]
        self.count = 0

    def _hash(self, key):
        text = str(key).strip().lower()
        total = 0
        for char in text:
            total = (total * 31 + ord(char)) % self.capacity
        return total

    def put(self, key, value):
        key = str(key).strip().lower()
        index = self._hash(key)
        bucket = self.buckets[index]
        for pair in bucket:
            if pair[0] == key:
                pair[1] = value
                return
        bucket.append([key, value])
        self.count += 1

    def get(self, key, default=None):
        key = str(key).strip().lower()
        index = self._hash(key)
        for stored_key, value in self.buckets[index]:
            if stored_key == key:
                return value
        return default

    def remove(self, key):
        key = str(key).strip().lower()
        index = self._hash(key)
        bucket = self.buckets[index]
        for i, pair in enumerate(bucket):
            if pair[0] == key:
                value = pair[1]
                del bucket[i]
                self.count -= 1
                return value
        return None

    def clear(self):
        self.buckets = [[] for _ in range(self.capacity)]
        self.count = 0
