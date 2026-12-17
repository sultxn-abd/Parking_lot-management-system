from stack import Stack
import re


class ParkingManager:
    def __init__(self, capacity=5):
        if not isinstance(capacity, int) or isinstance(capacity, bool) or capacity <= 0:
            raise ValueError('Capacity must be a positive integer.')
        self.capacity = capacity
        self.parking_stack = Stack(capacity)
        self.temporary_stack = Stack(capacity)

    @staticmethod
    def normalize_vehicle(vehicle):
        if not isinstance(vehicle, str):
            return None
        vehicle = '-'.join(vehicle.strip().upper().split())
        if 3 <= len(vehicle) <= 15 and re.fullmatch(r'[A-Z0-9]+(?:-[A-Z0-9]+)*', vehicle):
            return vehicle
        return None

    def get_parked_vehicles(self):
        return self.parking_stack.get_all()

    def get_temporary_vehicles(self):
        return self.temporary_stack.get_all()

    def available_spaces(self):
        return self.capacity - self.parking_stack.size() - self.temporary_stack.size()

    def search_vehicle(self, vehicle):
        vehicle = self.normalize_vehicle(vehicle)
        for location, vehicles in [('main', self.get_parked_vehicles()),
                                   ('temporary', self.get_temporary_vehicles())]:
            if vehicle in vehicles:
                return {'location': location, 'position': vehicles.index(vehicle) + 1}
        return None

    def vehicle_exists(self, vehicle):
        return self.search_vehicle(vehicle) is not None

    def park_vehicle(self, vehicle):
        vehicle = self.normalize_vehicle(vehicle)
        if vehicle is None or self.vehicle_exists(vehicle):
            return False
        # Relocation ke waqt new parking lock rakho.
        if self.available_spaces() <= 0 or not self.temporary_stack.is_empty():
            return False
        return self.parking_stack.push(vehicle)

    @staticmethod
    def _transfer(source, destination):
        # Pehle capacity check, phir pop aur push.
        if source.is_empty() or destination.is_full():
            return False
        vehicle = source.pop()
        if not destination.push(vehicle):
            source.push(vehicle)
            return False
        return True

    def move_to_temporary(self):
        return self._transfer(self.parking_stack, self.temporary_stack)

    def restore_vehicle(self):
        return self._transfer(self.temporary_stack, self.parking_stack)

    def restore_all(self):
        while not self.temporary_stack.is_empty():
            if not self.restore_vehicle():
                return False
        return True

    def remove_vehicle(self, vehicle):
        vehicle = self.normalize_vehicle(vehicle)
        result = self.search_vehicle(vehicle)
        if result is None:
            return False
        # Blocking vehicles ko opposite stack mein move karo.
        if result['location'] == 'main':
            source, destination = self.parking_stack, self.temporary_stack
        else:
            source, destination = self.temporary_stack, self.parking_stack
        while source.peek() != vehicle:
            if not self._transfer(source, destination):
                return False
        source.pop()
        # Departure ke baad sab remaining vehicles restore karo.
        return self.restore_all()

    def display_parking(self):
        print('\n----- PARKING STATUS -----')
        print('Main Stack (top first):', list(reversed(self.get_parked_vehicles())))
        print('Temporary Stack (top first):', list(reversed(self.get_temporary_vehicles())))
        print('Available spaces:', self.available_spaces())
        print('--------------------------')


if __name__ == '__main__':
    parking = ParkingManager(5)
    for vehicle in ['Car-101', 'Car-102', 'Car-103']:
        print(vehicle, 'parked:', parking.park_vehicle(vehicle))
    parking.display_parking()
    print('Removed Car-102:', parking.remove_vehicle('Car-102'))
    parking.display_parking()
