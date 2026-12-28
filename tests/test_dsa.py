import unittest
from dsa.linked_list import LinkedList
from dsa.hash_table import HashTable
from dsa.queue import Queue
from dsa.stack import Stack
from dsa.searching import linear_search
from dsa.sorting import bubble_sort, insertion_sort
from dsa.matching import suggest_matches


class TestDSA(unittest.TestCase):
    def test_linked_list(self):
        linked = LinkedList()
        linked.append({"id": 1, "name": "Keys"})
        linked.append({"id": 2, "name": "Bottle"})
        self.assertEqual(linked.find(2)["name"], "Bottle")
        self.assertEqual(linked.delete(1)["name"], "Keys")
        self.assertEqual(len(linked), 1)

    def test_hash_table_collision_and_missing(self):
        table = HashTable(capacity=3)
        table.put("alpha", 1)
        table.put("beta", 2)
        self.assertEqual(table.get("alpha"), 1)
        self.assertIsNone(table.get("missing"))
        self.assertEqual(table.remove("beta"), 2)

    def test_queue_fifo_and_empty(self):
        queue = Queue()
        self.assertIsNone(queue.dequeue())
        queue.enqueue("first")
        queue.enqueue("second")
        self.assertEqual(queue.dequeue(), "first")
        self.assertEqual(queue.dequeue(), "second")
        self.assertTrue(queue.is_empty())

    def test_stack_lifo_and_empty(self):
        stack = Stack()
        self.assertIsNone(stack.pop())
        stack.push("first")
        stack.push("second")
        self.assertEqual(stack.pop(), "second")
        self.assertEqual(stack.pop(), "first")
        self.assertTrue(stack.is_empty())

    def test_search_and_sorts(self):
        data = [{"name": "Wallet"}, {"name": "Keys"}, {"name": "Bottle"}]
        found, comparisons = linear_search(data, "not-here")
        self.assertEqual(found, [])
        self.assertEqual(comparisons, 3)
        bubble, _ = bubble_sort(data)
        insertion, _ = insertion_sort(data)
        self.assertEqual([x["name"] for x in bubble], ["Bottle", "Keys", "Wallet"])
        self.assertEqual([x["name"] for x in insertion], ["Bottle", "Keys", "Wallet"])

    def test_matching(self):
        lost = {"name": "Blue Bottle", "category": "Bottle", "location": "Library",
                "date": "2026-12-20", "report_type": "lost"}
        found = [{"id": 2, "name": "Blue Bottle", "category": "Bottle",
                  "location": "Library", "date": "2026-12-21",
                  "report_type": "found", "status": "active"}]
        matches = suggest_matches(lost, found)
        self.assertEqual(matches[0]["item"]["id"], 2)
        self.assertGreaterEqual(matches[0]["score"], 3)


if __name__ == "__main__":
    unittest.main()
