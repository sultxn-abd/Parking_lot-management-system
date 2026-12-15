
from stack import Stack


class ParkingManager:

    def __init__(self, capacity):
        self.capacity = capacity
        self.parking_stack = Stack(capacity)
        self.temporary_stack = Stack(capacity)

    # Park a vehicle
    def park_vehicle(self, vehicle):

        if self.parking_stack.is_full():
            print("Parking is Full!")
            return

        self.parking_stack.push(vehicle)
        print(vehicle, "parked successfully.")

    # Remove a vehicle
    def remove_vehicle(self, vehicle):

        if self.parking_stack.is_empty():
            print("Parking is Empty!")
            return

        found = False

        # Find required vehicle
        while not self.parking_stack.is_empty():

            current = self.parking_stack.pop()

            if current == vehicle:
                found = True
                print(vehicle, "removed successfully.")
                break

            self.temporary_stack.push(current)

        # Restore remaining vehicles
        while not self.temporary_stack.is_empty():
            self.parking_stack.push(
                self.temporary_stack.pop()
            )

        if not found:
            print("Vehicle not found!")

    # Display all parked vehicles
    def display_parking(self):

        if self.parking_stack.is_empty():
            print("Parking is Empty!")
            return

        print("\n----- PARKING STATUS -----")
        print("Vehicles currently parked:")

        for vehicle in reversed(self.parking_stack.items):
            print(vehicle)

        print("--------------------------")


# Main Program
if __name__ == "__main__":

    parking = ParkingManager(5)

    # Add vehicles
    parking.park_vehicle("Car-101")
    parking.park_vehicle("Car-102")
    parking.park_vehicle("Car-103")

    # Display parking
    parking.display_parking()

    # Remove vehicle
    parking.remove_vehicle("Car-102")

    # Display updated parking
    parking.display_parking()
