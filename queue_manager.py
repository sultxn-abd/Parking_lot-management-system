import time
# PARKING LOT MANAGEMENT SYSTEM
# MODULE: QUEUE MANAGER

class QueueManager:

    def __init__(self):
        self.queue = []
        self.history = {}

    # Vehicle ko waiting queue mein add karna
    def enqueue(self, vehicle):
        self.queue.append(vehicle)
        return True

    # Queue se next vehicle nikalna
    def dequeue(self):
        if self.is_empty():
            return None
        return self.queue.pop(0)

    # Queue empty hai ya nahi
    def is_empty(self):
        return len(self.queue) == 0

    # Queue mein vehicles check karna
    def display_queue(self):
        return self.queue

    # Next vehicle dekhna (nikalna nahi)
    def peek(self):
        if self.is_empty():
            return None
        return self.queue[0]

    # Queue mein kitni gaadiyan hain
    def size(self):
        return len(self.queue)

    # Parking khaali ho to queue ka pehla vehicle park karo
    def admit_next(self, parking):
        if self.is_empty():
            return None
        next_vehicle = self.dequeue()
        parking.push(next_vehicle)
        return next_vehicle

     # Gaadi ka arrival time save karna
    def record_arrival(self, vehicle):
        self.history[vehicle] = {
            "arrival": time.time(),
            "departure": None,
            "fee": 0
        }

    # Departure time save karna aur fee nikalna
    def record_departure(self, vehicle, rate_per_hour=50):
        if vehicle not in self.history:
            return None
        record = self.history[vehicle]
        record["departure"] = time.time()
        hours = (record["departure"] - record["arrival"]) / 3600
        record["fee"] = round(max(1, hours) * rate_per_hour, 2)
        return record["fee"]
