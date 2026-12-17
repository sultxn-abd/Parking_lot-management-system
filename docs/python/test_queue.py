import unittest
from unittest.mock import patch

from queue_manager import QueueManager
from stack import Stack


class TestQueueManager(unittest.TestCase):
    def setUp(self):
        self.queue = QueueManager()
        self.parking = Stack(2)

    def test_empty_queue(self):
        self.assertTrue(self.queue.is_empty())
        self.assertIsNone(self.queue.peek())
        self.assertIsNone(self.queue.dequeue())
        self.assertIsNone(self.queue.admit_next(self.parking))
        self.assertEqual(self.queue.size(), 0)

    def test_fifo(self):
        for vehicle in ("ABC-101", "ABC-102", "ABC-103"):
            self.assertTrue(self.queue.enqueue(vehicle))
        self.assertEqual(self.queue.peek(), "ABC-101")
        self.assertEqual(self.queue.size(), 3)
        self.assertEqual(self.queue.dequeue(), "ABC-101")
        self.assertEqual(self.queue.dequeue(), "ABC-102")
        self.assertEqual(self.queue.dequeue(), "ABC-103")

    def test_normalization_and_duplicate_waiting(self):
        self.assertTrue(self.queue.enqueue(" abc 101 "))
        self.assertFalse(self.queue.enqueue("ABC-101"))
        self.assertEqual(self.queue.display_queue(), ["ABC-101"])

    def test_invalid_vehicle(self):
        for invalid in ("", "  ", None, "!!", "--->", "----", "TOO-LONG-123456789"):
            self.assertFalse(self.queue.enqueue(invalid))
            self.assertFalse(self.queue.record_arrival(invalid))
        self.assertTrue(self.queue.is_empty())

    def test_display_returns_copy(self):
        self.queue.enqueue("ABC-101")
        self.queue.display_queue().clear()
        self.assertEqual(self.queue.size(), 1)

    def test_full_parking_preserves_queue(self):
        self.parking.push("AAA-101")
        self.parking.push("AAA-102")
        self.queue.enqueue("ABC-101")
        self.assertIsNone(self.queue.admit_next(self.parking))
        self.assertEqual(self.queue.peek(), "ABC-101")
        self.assertEqual(self.queue.history, {})

    def test_admission_fifo_and_history(self):
        self.queue.enqueue("ABC-101")
        self.queue.enqueue("ABC-102")
        self.assertEqual(self.queue.history, {})
        with patch("queue_manager.time.time", return_value=100):
            self.assertEqual(self.queue.admit_next(self.parking), "ABC-101")
        self.assertEqual(self.parking.get_all(), ["ABC-101"])
        self.assertEqual(self.queue.display_queue(), ["ABC-102"])
        self.assertEqual(self.queue.history["ABC-101"][0]["arrival"], 100)

    def test_duplicate_in_raw_stack_is_not_admitted(self):
        self.queue.enqueue("ABC-101")
        self.parking.push("ABC-101")
        self.assertIsNone(self.queue.admit_next(self.parking))
        self.assertEqual(self.parking.get_all(), ["ABC-101"])
        self.assertEqual(self.queue.display_queue(), ["ABC-101"])

    def test_admission_with_manager_interface(self):
        class Manager:
            def __init__(self):
                self.stack = Stack(1)
            def park_vehicle(self, vehicle):
                return self.stack.push(vehicle)

        manager = Manager()
        self.queue.enqueue("ABC-101")
        self.queue.enqueue("ABC-102")
        self.assertEqual(self.queue.admit_next(manager), "ABC-101")
        self.assertIsNone(self.queue.admit_next(manager))
        self.assertEqual(self.queue.display_queue(), ["ABC-102"])

    def test_cancel_waiting_preserves_order(self):
        for vehicle in ("ABC-101", "ABC-102", "ABC-103"):
            self.queue.enqueue(vehicle)
        self.assertTrue(self.queue.remove_waiting("abc-102"))
        self.assertFalse(self.queue.remove_waiting("ABC-999"))
        self.assertEqual(self.queue.display_queue(), ["ABC-101", "ABC-103"])
        self.assertEqual(self.queue.history, {})

    def test_duplicate_active_vehicle(self):
        self.assertTrue(self.queue.record_arrival("ABC-101"))
        self.assertFalse(self.queue.record_arrival("abc-101"))
        self.assertFalse(self.queue.enqueue("ABC-101"))
        self.assertEqual(len(self.queue.history["ABC-101"]), 1)

    def test_minimum_fee(self):
        with patch("queue_manager.time.time", side_effect=[100, 160]):
            self.queue.record_arrival("ABC-101")
            self.assertEqual(self.queue.record_departure("ABC-101"), 50)

    def test_fee_for_two_and_half_hours(self):
        with patch("queue_manager.time.time", side_effect=[100, 9100]):
            self.queue.record_arrival("ABC-101")
            self.assertEqual(self.queue.record_departure("ABC-101"), 125)

    def test_custom_rate(self):
        with patch("queue_manager.time.time", side_effect=[100, 7300]):
            self.queue.record_arrival("ABC-101")
            self.assertEqual(self.queue.record_departure("ABC-101", 80), 160)

    def test_invalid_rate_does_not_close_visit(self):
        self.queue.record_arrival("ABC-101")
        with self.assertRaises(ValueError):
            self.queue.record_departure("ABC-101", -10)
        self.assertTrue(self.queue.has_active_visit("ABC-101"))

    def test_duplicate_departure(self):
        self.queue.record_arrival("ABC-101")
        self.assertEqual(self.queue.record_departure("ABC-101"), 50)
        self.assertIsNone(self.queue.record_departure("ABC-101"))

    def test_unknown_departure(self):
        self.assertIsNone(self.queue.record_departure("ABC-999"))

    def test_multiple_visits(self):
        self.queue.record_arrival("ABC-101")
        self.queue.record_departure("ABC-101")
        self.queue.record_arrival("ABC-101")
        self.assertEqual(len(self.queue.history["ABC-101"]), 2)
        self.assertIsNotNone(self.queue.history["ABC-101"][0]["departure"])
        self.assertIsNone(self.queue.history["ABC-101"][1]["departure"])

    def test_admit_after_departure(self):
        self.parking.push("ABC-101")
        self.parking.push("ABC-102")
        self.queue.record_arrival("ABC-101")
        self.queue.record_arrival("ABC-102")
        self.queue.enqueue("ABC-103")
        removed = self.parking.pop()
        self.queue.record_departure(removed)
        self.assertEqual(self.queue.admit_next(self.parking), "ABC-103")
        self.assertEqual(self.parking.get_all(), ["ABC-101", "ABC-103"])
        self.assertTrue(self.queue.is_empty())


if __name__ == "__main__":
    unittest.main()
