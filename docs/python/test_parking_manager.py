import unittest
from parking_manager import ParkingManager


class TestParkingManager(unittest.TestCase):
    def setUp(self):
        self.p = ParkingManager(5)

    def fill(self):
        for i in range(1, 6):
            self.assertTrue(self.p.park_vehicle(f'CAR-{i}'))

    def test_capacity(self):
        self.fill()
        self.assertFalse(self.p.park_vehicle('CAR-6'))
        self.assertEqual(self.p.available_spaces(), 0)

    def test_duplicate(self):
        self.assertTrue(self.p.park_vehicle('car-1'))
        self.assertFalse(self.p.park_vehicle(' CAR-1 '))

    def test_invalid(self):
        for v in ['', None, 123, 'A', 'CAR@1']:
            self.assertFalse(self.p.park_vehicle(v))

    def test_middle_removal(self):
        self.fill()
        self.assertTrue(self.p.remove_vehicle('CAR-3'))
        self.assertEqual(self.p.get_parked_vehicles(), ['CAR-1','CAR-2','CAR-4','CAR-5'])
        self.assertEqual(self.p.get_temporary_vehicles(), [])

    def test_bottom_removal(self):
        self.fill()
        self.assertTrue(self.p.remove_vehicle('CAR-1'))
        self.assertEqual(self.p.get_parked_vehicles(), ['CAR-2','CAR-3','CAR-4','CAR-5'])

    def test_top_removal(self):
        self.fill()
        self.assertTrue(self.p.remove_vehicle('CAR-5'))
        self.assertEqual(self.p.available_spaces(), 1)

    def test_missing(self):
        self.fill()
        self.p.move_to_temporary()
        before = self.p.get_parked_vehicles(), self.p.get_temporary_vehicles()
        self.assertFalse(self.p.remove_vehicle('CAR-9'))
        self.assertEqual(before, (self.p.get_parked_vehicles(), self.p.get_temporary_vehicles()))

    def test_empty(self):
        self.assertFalse(self.p.remove_vehicle('CAR-1'))
        self.assertFalse(self.p.move_to_temporary())
        self.assertFalse(self.p.restore_vehicle())

    def test_search(self):
        self.fill()
        self.p.move_to_temporary()
        self.assertEqual(self.p.search_vehicle('CAR-5'), {'location':'temporary','position':1})
        self.assertEqual(self.p.search_vehicle('CAR-2'), {'location':'main','position':2})
        self.assertIsNone(self.p.search_vehicle('CAR-9'))

    def test_combined_capacity(self):
        self.fill()
        self.p.move_to_temporary()
        self.assertEqual(self.p.available_spaces(), 0)
        self.assertFalse(self.p.park_vehicle('CAR-6'))

    def test_restore_one(self):
        self.fill()
        self.p.move_to_temporary()
        self.p.move_to_temporary()
        self.assertTrue(self.p.restore_vehicle())
        self.assertEqual(self.p.get_parked_vehicles()[-1], 'CAR-4')

    def test_restore_all(self):
        self.fill()
        original = self.p.get_parked_vehicles()
        for _ in range(5):
            self.assertTrue(self.p.move_to_temporary())
        self.assertTrue(self.p.restore_all())
        self.assertEqual(self.p.get_parked_vehicles(), original)

    def test_temporary_removal(self):
        self.fill()
        for _ in range(3):
            self.p.move_to_temporary()
        self.assertTrue(self.p.remove_vehicle('CAR-4'))
        self.assertEqual(self.p.get_parked_vehicles(), ['CAR-1','CAR-2','CAR-3','CAR-5'])

    def test_main_removal_during_relocation(self):
        self.fill()
        self.p.move_to_temporary()
        self.assertTrue(self.p.remove_vehicle('CAR-2'))
        self.assertEqual(self.p.get_parked_vehicles(), ['CAR-1','CAR-3','CAR-4','CAR-5'])

    def test_snapshot(self):
        self.fill()
        self.p.get_parked_vehicles().clear()
        self.assertEqual(self.p.available_spaces(), 0)


if __name__ == '__main__':
    unittest.main()
