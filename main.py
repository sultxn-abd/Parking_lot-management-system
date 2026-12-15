from stack import Stack
from queue_manager import QueueManager


def main():
    print("===== PARKING LOT MANAGEMENT SYSTEM =====")

    parking = Stack(capacity=5)
    waiting = QueueManager()

    while True:
        print("\n1. Park Vehicle")
        print("2. Remove Vehicle")
        print("3. Display Parked Vehicles")
        print("4. Display Waiting Queue")
        print("5. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            vehicle = input("Enter Vehicle Number: ")
            if parking.push(vehicle):
                print("Vehicle Parked Successfully!")
                waiting.record_arrival(vehicle)
            else:
                print("Parking Full! Added to Waiting Queue.")
                waiting.enqueue(vehicle)

        elif choice == "2":
            removed = parking.pop()
            if removed:
                print("Removed Vehicle:", removed)
                fee = waiting.record_departure(removed)
                print("Parking Fee:", fee)
                if not waiting.is_empty():
                    next_vehicle = waiting.dequeue()
                    parking.push(next_vehicle)
                    print("Waiting Vehicle Parked:", next_vehicle)
            else:
                print("Parking is Empty!")

        elif choice == "3":
            print("Parked Vehicles:", parking.items)

        elif choice == "4":
            print("Waiting Queue:", waiting.display_queue())

        elif choice == "5":
            print("Thank You!")
            break

        else:
            print("Invalid Choice!")


if __name__ == "__main__":
    main()