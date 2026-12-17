import math
import re
import time


class QueueManager:
    """FIFO waiting queue and parking visit history."""

    def __init__(self):
        self.queue = []
        self.history = {}

    @staticmethod
    def normalize_vehicle(vehicle):
        if not isinstance(vehicle, str):
            return None
        vehicle = "-".join(vehicle.strip().upper().split())
        if not re.fullmatch(r"[A-Z0-9-]{3,15}", vehicle):
            return None
        if not any(char.isalnum() for char in vehicle):
            return None
        return vehicle

    def has_active_visit(self, vehicle):
        vehicle = self.normalize_vehicle(vehicle)
        visits = self.history.get(vehicle, [])
        return bool(visits and visits[-1]["departure"] is None)

    # Vehicle ko waiting queue ke end mein add karna
    def enqueue(self, vehicle):
        vehicle = self.normalize_vehicle(vehicle)
        if not vehicle or vehicle in self.queue or self.has_active_visit(vehicle):
            return False
        self.queue.append(vehicle)
        return True

    # FIFO: sab se pehle aane wali vehicle pehle niklegi
    def dequeue(self):
        if self.is_empty():
            return None
        return self.queue.pop(0)

    def is_empty(self):
        return len(self.queue) == 0

    def display_queue(self):
        return self.queue.copy()

    def peek(self):
        if self.is_empty():
            return None
        return self.queue[0]

    def size(self):
        return len(self.queue)

    # Parking mein jagah ho tabhi queue se vehicle remove karo
    def admit_next(self, parking):
        next_vehicle = self.peek()
        if next_vehicle is None or self.has_active_visit(next_vehicle):
            return None

        # Supports ParkingManager and the original Stack class
        if hasattr(parking, "park_vehicle"):
            parked = parking.park_vehicle(next_vehicle)
        else:
            if next_vehicle in parking.get_all():
                return None
            parked = parking.push(next_vehicle)

        if not parked:
            return None

        self.dequeue()
        self.record_arrival(next_vehicle)
        return next_vehicle

    # Har visit ka alag record; waiting time parking fee mein include nahi
    def record_arrival(self, vehicle):
        vehicle = self.normalize_vehicle(vehicle)
        if not vehicle or self.has_active_visit(vehicle):
            return False
        self.history.setdefault(vehicle, []).append({
            "arrival": time.time(),
            "departure": None,
            "fee": 0
        })
        return True

    # Minimum charge ek hour ka, uske baad actual duration ke mutabiq
    def record_departure(self, vehicle, rate_per_hour=50):
        vehicle = self.normalize_vehicle(vehicle)
        if not self.has_active_visit(vehicle):
            return None

        if not isinstance(rate_per_hour, (int, float)) or not math.isfinite(rate_per_hour) or rate_per_hour < 0:
            raise ValueError("Parking rate must be a non-negative number.")

        record = self.history[vehicle][-1]
        departure = max(time.time(), record["arrival"])
        hours = (departure - record["arrival"]) / 3600
        fee = round(max(1, hours) * rate_per_hour, 2)

        record["departure"] = departure
        record["fee"] = fee
        return fee

    # Waiting vehicle cancel karne se baqi queue ka order change nahi hota
    def remove_waiting(self, vehicle):
        vehicle = self.normalize_vehicle(vehicle)
        if vehicle not in self.queue:
            return False
        self.queue.remove(vehicle)
        return True
