from pathlib import Path

from stack import Stack
from queue_manager import QueueManager
from storage import save_data, load_data


# CLI demo uses its own data file, separate from the PARKSIM GUI.
DATA_FILE = Path(__file__).resolve().parent / "cli_data" / "parking_data.json"


def create_state(parking, waiting):
    return {
        "parked": parking.get_all(),
        "waiting": waiting.display_queue(),
        "history": waiting.history
    }


def restore_state(data, capacity=5):
    parking = Stack(capacity)
    waiting = QueueManager()
    if data == {}:
        return parking, waiting

    parked = data.get("parked")
    queued = data.get("waiting")
    history = data.get("history")
    if not isinstance(parked, list) or not isinstance(queued, list) or not isinstance(history, dict):
        raise ValueError("Invalid parking data format.")

    all_vehicles = parked + queued
    if any(not isinstance(v, str) or waiting.normalize_vehicle(v) != v for v in all_vehicles):
        raise ValueError("Invalid saved vehicle number.")
    if len(set(all_vehicles)) != len(all_vehicles) or len(parked) > capacity:
        raise ValueError("Invalid saved parking capacity or duplicate vehicles.")

    active = set()
    for vehicle, visits in history.items():
        if waiting.normalize_vehicle(vehicle) != vehicle or not isinstance(visits, list) or not visits:
            raise ValueError("Invalid visit history.")
        for index, visit in enumerate(visits):
            if not isinstance(visit, dict) or not {"arrival", "departure", "fee"} <= visit.keys():
                raise ValueError("Invalid visit record.")
            arrival, departure, fee = visit["arrival"], visit["departure"], visit["fee"]
            if not isinstance(arrival, (int, float)) or not isinstance(fee, (int, float)):
                raise ValueError("Invalid visit values.")
            if departure is None:
                if index != len(visits) - 1:
                    raise ValueError("Invalid active visit.")
                active.add(vehicle)
            elif not isinstance(departure, (int, float)) or departure < arrival:
                raise ValueError("Invalid departure time.")
    if active != set(parked):
        raise ValueError("Saved active history does not match parked vehicles.")

    waiting.history = history
    for vehicle in parked:
        parking.push(vehicle)
    for vehicle in queued:
        waiting.enqueue(vehicle)
    return parking, waiting


def main():
    print("===== PARKING LOT MANAGEMENT SYSTEM =====")
    try:
        parking, waiting = restore_state(load_data(DATA_FILE))
    except (OSError, ValueError) as error:
        print("Unable to load parking:", error)
        return

    while True:
        print("\n1. Park Vehicle")
        print("2. Remove Top Vehicle")
        print("3. Display Parked Vehicles")
        print("4. Display Waiting Queue")
        print("5. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            vehicle = waiting.normalize_vehicle(input("Enter Vehicle Number: "))
            if not vehicle:
                print("Invalid vehicle number.")
            elif vehicle in parking.get_all() or vehicle in waiting.display_queue():
                print("Vehicle already exists.")
            elif parking.push(vehicle):
                waiting.record_arrival(vehicle)
                print("Vehicle Parked Successfully!")
            elif waiting.enqueue(vehicle):
                print("Parking Full! Added to Waiting Queue.")

        elif choice == "2":
            removed = parking.pop()
            if removed is None:
                print("Parking is Empty!")
            else:
                print("Removed Vehicle:", removed)
                print("Parking Fee:", waiting.record_departure(removed))
                next_vehicle = waiting.admit_next(parking)
                if next_vehicle:
                    print("Waiting Vehicle Parked:", next_vehicle)

        elif choice == "3":
            print("Parked Vehicles:", parking.get_all())

        elif choice == "4":
            print("Waiting Queue:", waiting.display_queue())

        elif choice == "5":
            print("Thank You!")
            break

        else:
            print("Invalid Choice!")
            continue

        try:
            DATA_FILE.parent.mkdir(exist_ok=True)
            save_data(DATA_FILE, create_state(parking, waiting))
        except (OSError, ValueError) as error:
            print("Unable to save parking:", error)


if __name__ == "__main__":
    main()
