"""Browser adapter. The actual operations run in the original Python classes."""
import json
import math
import copy
import time
from parking_manager import ParkingManager
from queue_manager import QueueManager

class TracedParking(ParkingManager):
    def __init__(self):
        super().__init__(5)
        self.trace = None
    def _transfer(self, source, destination):
        result = super()._transfer(source, destination)
        if result and self.trace:
            self.trace()
        return result

class WebParking:
    def __init__(self):
        self.parking = TracedParking()
        self.waiting = QueueManager()
        self.events = []
        self.counter = 101
        self.frames = []
        self.parking.trace = self.frame

    def snapshot(self):
        return {"parked": self.parking.get_parked_vehicles(),
                "temporary": self.parking.get_temporary_vehicles(),
                "waiting": self.waiting.display_queue(),
                "history": copy.deepcopy(self.waiting.history),
                "events": copy.deepcopy(self.events),
                "counter": self.counter, "capacity": self.parking.capacity}

    def frame(self):
        state = self.snapshot()
        if not self.frames or self.frames[-1] != state:
            self.frames.append(state)

    def load(self, data):
        if not isinstance(data, dict):
            raise ValueError("Invalid saved data.")
        groups = [data.get(k) for k in ("parked", "temporary", "waiting")]
        if not all(isinstance(g, list) for g in groups):
            raise ValueError("Invalid vehicle lists.")
        main, temp, waiting = groups
        vehicles = main + temp + waiting
        if any(not isinstance(v, str) or self.parking.normalize_vehicle(v) != v for v in vehicles):
            raise ValueError("Invalid vehicle number.")
        if len(set(vehicles)) != len(vehicles) or len(main) + len(temp) > 5:
            raise ValueError("Invalid parking capacity or duplicates.")
        history = data.get("history")
        if not isinstance(history, dict):
            raise ValueError("Invalid visit history.")
        active = set()
        for v, visits in history.items():
            if self.parking.normalize_vehicle(v) != v or not isinstance(visits, list) or not visits:
                raise ValueError("Invalid history.")
            for i, visit in enumerate(visits):
                if not isinstance(visit, dict):
                    raise ValueError("Invalid visit.")
                for key in ("arrival", "fee"):
                    val = visit.get(key)
                    if type(val) not in (int, float) or not math.isfinite(val) or val < 0:
                        raise ValueError("Invalid visit value.")
                dep = visit.get("departure")
                if dep is None:
                    if i != len(visits)-1:
                        raise ValueError("Invalid active visit.")
                    active.add(v)
                elif type(dep) not in (int, float) or not math.isfinite(dep) or dep < visit["arrival"]:
                    raise ValueError("Invalid departure.")
        if active != set(main + temp):
            raise ValueError("Active visits do not match parked vehicles.")
        self.parking.parking_stack.items = list(main)
        self.parking.temporary_stack.items = list(temp)
        self.waiting.queue = list(waiting)
        self.waiting.history = copy.deepcopy(history)
        events = data.get("events", [])
        self.events = [e for e in events if isinstance(e, dict) and isinstance(e.get("message"), str) and type(e.get("time")) in (int,float) and math.isfinite(e["time"])][-60:] if isinstance(events, list) else []
        counter = data.get("counter", 101)
        self.counter = counter if isinstance(counter,int) and 101 <= counter <= 999999 else 101

    def note(self, message):
        self.events.append({"time": time.time(), "message": message})
        self.events = self.events[-60:]

    def admit(self):
        admitted = []
        while self.parking.temporary_stack.is_empty() and self.parking.available_spaces() > 0:
            vehicle = self.waiting.admit_next(self.parking)
            if vehicle is None:
                break
            admitted.append(vehicle)
            self.frame()
        return admitted

    def arrive(self, vehicle):
        vehicle = self.parking.normalize_vehicle(vehicle)
        if not vehicle:
            return False, "Enter a valid plate (3–15 letters, numbers or hyphens)."
        if self.parking.vehicle_exists(vehicle) or vehicle in self.waiting.queue or self.waiting.has_active_visit(vehicle):
            return False, f"{vehicle} is already in the facility."
        # Existing waiting vehicles always receive priority.
        self.admit()
        if self.parking.park_vehicle(vehicle):
            self.waiting.record_arrival(vehicle)
            return True, f"{vehicle} parked in Zone A."
        if self.waiting.enqueue(vehicle):
            return True, f"{vehicle} joined the waiting queue."
        return False, "Unable to admit vehicle."

    def action(self, action, value=""):
        self.frames = []
        before = self.snapshot()
        ok, message, found = True, "", None
        if action == "arrive":
            ok, message = self.arrive(value)
        elif action == "auto":
            while True:
                v = f"KHI-{self.counter}"
                self.counter += 1
                if not self.parking.vehicle_exists(v) and v not in self.waiting.queue:
                    break
            ok, message = self.arrive(v)
        elif action == "depart":
            v = self.parking.normalize_vehicle(value)
            if not self.parking.vehicle_exists(v):
                ok, message = False, "Select a parked or temporary vehicle first."
            elif self.parking.remove_vehicle(v):
                fee = self.waiting.record_departure(v)
                self.frame()
                admitted = self.admit()
                message = f"{v} departed. Fee: Rs. {fee or 0:.2f}."
                if admitted:
                    message += " Admitted: " + ", ".join(admitted) + "."
            else:
                self.load(before)
                self.frames = []
                ok, message = False, "Departure could not be completed."
        elif action == "move":
            v = self.parking.parking_stack.peek()
            ok = self.parking.move_to_temporary()
            message = f"{v} moved to temporary stack." if ok else "Main stack is empty."
        elif action in ("restore", "restore_all"):
            v = self.parking.temporary_stack.peek()
            if not v:
                ok, message = False, "Temporary stack is empty."
            else:
                ok = self.parking.restore_vehicle() if action == "restore" else self.parking.restore_all()
                admitted = self.admit() if ok else []
                message = (f"{v} restored." if action == "restore" else "All temporary vehicles restored.") if ok else "Restore failed."
                if admitted:
                    message += " Admitted: " + ", ".join(admitted) + "."
        elif action == "cancel":
            v = self.parking.normalize_vehicle(value)
            ok = self.waiting.remove_waiting(v)
            message = f"{v} removed from waiting queue." if ok else "Vehicle not in waiting queue."
            if ok:
                self.admit()
        elif action == "find":
            v = self.parking.normalize_vehicle(value)
            found = self.parking.search_vehicle(v)
            if not found and v in self.waiting.queue:
                found = {"location": "waiting", "position": self.waiting.queue.index(v) + 1}
            ok = found is not None
            message = f"{v} found in {found['location']} at position {found['position']}." if ok else "Vehicle not found."
        elif action in ("demo", "reset"):
            self.__init__()
            if action == "demo":
                for _ in range(7):
                    v = f"KHI-{self.counter}"
                    self.counter += 1
                    self.arrive(v)
                message = "Demo loaded: 5 parked and 2 waiting."
            else:
                message = "Parking and history reset."
        else:
            ok, message = False, "Unknown operation."
        self.note(message)
        self.frame()
        return {"ok": ok, "message": message, "found": found, "state": self.snapshot(), "frames": self.frames}

app = WebParking()
def initialize(raw):
    if raw:
        app.load(json.loads(raw))
    return json.dumps(app.snapshot(), allow_nan=False)

def dispatch(action, value=""):
    return json.dumps(app.action(action, value), allow_nan=False)
