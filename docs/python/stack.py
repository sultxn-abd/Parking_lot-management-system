# ==========================================
# PARKING LOT MANAGEMENT SYSTEM
# MODULE: STACK
# VERSION: 1.0
# ==========================================


class Stack:

    # 1. Stack initialize karna

    def __init__(self, capacity=5):
        self.items = []
        self.capacity = capacity

    # 2. Check karna stack empty hai ya nahi

    def is_empty(self):
        return len(self.items) == 0

    # 3. Check karna parking full hai ya nahi

    def is_full(self):
        return len(self.items) >= self.capacity

    # 4. Vehicle ko stack mein add karna

    def push(self, vehicle):

        if self.is_full():
            return False

        self.items.append(vehicle)
        return True

    # 5. Last vehicle ko remove karna

    def pop(self):

        if self.is_empty():
            return None

        return self.items.pop()

    # 6. Top vehicle dekhna without removing

    def peek(self):

        if self.is_empty():
            return None

        return self.items[-1]

    # 7. Total parked vehicles count karna

    def size(self):
        return len(self.items)

    # 8. Available parking spaces

    def available_spaces(self):
        return self.capacity - self.size()

    # 9. Saari parked vehicles return karna

    def get_all(self):
        return self.items.copy()


# ==========================================
# 10. STACK TESTING
# ==========================================

if __name__ == "__main__":

    parking = Stack(3)

    print("Parking Stack Testing")
    print("--------------------------")

    print("Empty:", parking.is_empty())

    print("Park ABC-101:", parking.push("ABC-101"))
    print("Park ABC-102:", parking.push("ABC-102"))
    print("Park ABC-103:", parking.push("ABC-103"))

    print("Parked Vehicles:", parking.get_all())

    print("Parking Full:", parking.is_full())

    print("Park ABC-104:", parking.push("ABC-104"))

    print("Top Vehicle:", parking.peek())

    print("Vehicle Removed:", parking.pop())

    print("Remaining Vehicles:", parking.get_all())

    print("Total Vehicles:", parking.size())

    print("Available Spaces:", parking.available_spaces())
    