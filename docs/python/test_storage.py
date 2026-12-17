import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from cli_main import create_state, restore_state
from queue_manager import QueueManager
from stack import Stack
from storage import save_data, load_data


class TestStorage(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "parking_data.json"

    def test_missing_file(self):
        self.assertEqual(load_data(self.path), {})

    def test_save_load(self):
        original = {"waiting": ["ABC-101"], "history": {}}
        save_data(self.path, original)
        self.assertEqual(load_data(self.path), original)

    def test_overwrite(self):
        save_data(self.path, {"value": 1})
        save_data(self.path, {"value": 2})
        self.assertEqual(load_data(self.path), {"value": 2})

    def test_corrupt_file_is_preserved(self):
        self.path.write_text("{broken", encoding="utf-8")
        with self.assertRaises(ValueError):
            load_data(self.path)
        self.assertEqual(self.path.read_text(encoding="utf-8"), "{broken")

    def test_empty_file(self):
        self.path.write_text("", encoding="utf-8")
        with self.assertRaises(ValueError):
            load_data(self.path)
        self.assertEqual(self.path.read_text(encoding="utf-8"), "")

    def test_invalid_root_type(self):
        self.path.write_text("[]", encoding="utf-8")
        with self.assertRaises(ValueError):
            load_data(self.path)

    def test_failed_save_preserves_previous_data(self):
        save_data(self.path, {"value": 1})
        with self.assertRaises(TypeError):
            save_data(self.path, {"value": object()})
        self.assertEqual(load_data(self.path), {"value": 1})
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_cli_state_roundtrip_preserves_order_and_history(self):
        parking = Stack(5)
        waiting = QueueManager()
        for vehicle in ("ABC-101", "ABC-102"):
            parking.push(vehicle)
            waiting.record_arrival(vehicle)
        waiting.enqueue("ABC-103")
        waiting.enqueue("ABC-104")
        waiting.record_arrival("ABC-100")
        waiting.record_departure("ABC-100")

        save_data(self.path, create_state(parking, waiting))
        restored_parking, restored_waiting = restore_state(load_data(self.path))
        self.assertEqual(restored_parking.get_all(), parking.get_all())
        self.assertEqual(restored_waiting.display_queue(), waiting.display_queue())
        self.assertEqual(restored_waiting.history, waiting.history)

    def test_invalid_saved_duplicates(self):
        with self.assertRaises(ValueError):
            restore_state({"parked": ["ABC-101"], "waiting": ["ABC-101"], "history": {}})

    def test_invalid_saved_history(self):
        with self.assertRaises(ValueError):
            restore_state({"parked": ["ABC-101"], "waiting": [], "history": {}})

    def test_cli_display_queue_does_not_exit(self):
        from cli_main import main
        with patch("cli_main.DATA_FILE", self.path), patch("builtins.input", side_effect=["4", "5"]), patch("builtins.print") as output:
            main()
        output.assert_any_call("Waiting Queue:", [])
        output.assert_any_call("Thank You!")


if __name__ == "__main__":
    unittest.main()
