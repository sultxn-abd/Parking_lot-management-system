
# ==========================================
# PARKSIM - PARKING LOT MANAGEMENT SYSTEM
# MODULE: VEHICLE OPERATOR CONTROLS
# VERSION: S1.5
# ==========================================

import re


# ==========================================
# 1. VEHICLE OPERATOR CLASS
# ==========================================

class VehicleOperator:

    def __init__(self, app):

        # Main GUI application ka reference

        self.app = app


    # ======================================
    # 2. VEHICLE NUMBER NORMALIZATION
    # ======================================

    def normalize_number(self, vehicle_number):

        vehicle_number = vehicle_number.strip().upper()

        # Extra spaces remove karna

        vehicle_number = re.sub(
            r"\s+",
            "-",
            vehicle_number
        )

        return vehicle_number


    # ======================================
    # 3. VEHICLE NUMBER VALIDATION
    # ======================================

    def validate_number(self, vehicle_number):

        if not vehicle_number:

            return False, "Please enter a vehicle number."

        if len(vehicle_number) < 3:

            return False, "Vehicle number is too short."

        if len(vehicle_number) > 15:

            return False, "Maximum 15 characters allowed."

        if not re.fullmatch(
            r"[A-Z0-9]+(?:-[A-Z0-9]+)*",
            vehicle_number
        ):

            return False, (
                "Only letters, numbers and hyphens "
                "are allowed."
            )

        return True, "Valid vehicle number."


    # ======================================
    # 4. DUPLICATE VEHICLE CHECK
    # ======================================

    def vehicle_exists(self, vehicle_number):

        if vehicle_number in self.app.parked_vehicles:

            return True

        if vehicle_number in self.app.waiting_vehicles:

            return True

        if vehicle_number in self.app.temporary_vehicles:

            return True

        return False


    # ======================================
    # 5. PARK SPECIFIC VEHICLE
    # ======================================

    def park_vehicle(self, vehicle_number):

        if self.app.relocation_active:

            return False, (
                "Restore temporary vehicles first."
            )

        vehicle_number = self.normalize_number(
            vehicle_number
        )

        valid, message = self.validate_number(
            vehicle_number
        )

        if not valid:

            return False, message

        if self.vehicle_exists(vehicle_number):

            return False, (
                f"{vehicle_number} already exists "
                "in the parking system."
            )

        # Agar parking space available hai

        if self.app.total_occupied < self.app.capacity:

            self.app.parked_vehicles.append(
                vehicle_number
            )

            return True, (
                f"{vehicle_number} parked successfully."
            )

        # Parking full ho to waiting queue mein add karo

        self.app.waiting_vehicles.append(
            vehicle_number
        )

        position = len(self.app.waiting_vehicles)

        return True, (
            f"{vehicle_number} joined waiting queue. "
            f"Position: {position}"
        )


    # ======================================
    # 6. ADMIT NEXT WAITING VEHICLE
    # ======================================

    def admit_waiting_vehicle(self):

        if not self.app.waiting_vehicles:

            return None

        if self.app.total_occupied >= self.app.capacity:

            return None

        # FIFO - First waiting vehicle remove karna

        vehicle = self.app.waiting_vehicles.pop(0)

        # Main parking Stack mein push karna

        self.app.parked_vehicles.append(vehicle)

        return vehicle


    # ======================================
    # 7. REMOVE SPECIFIC VEHICLE
    # ======================================

    def remove_vehicle(self, vehicle_number):

        if self.app.relocation_active:

            return False, (
                "Restore temporary vehicles first."
            )

        vehicle_number = self.normalize_number(
            vehicle_number
        )

        valid, message = self.validate_number(
            vehicle_number
        )

        if not valid:

            return False, message

        # Waiting vehicle apni request cancel kar sakti hai

        if vehicle_number in self.app.waiting_vehicles:

            self.app.waiting_vehicles.remove(
                vehicle_number
            )

            return True, (
                f"{vehicle_number} removed "
                "from waiting queue."
            )

        if vehicle_number not in self.app.parked_vehicles:

            return False, (
                f"{vehicle_number} was not found."
            )

        relocated_count = 0

        # Blocking vehicles ko temporary Stack mein move karo

        while self.app.parked_vehicles[-1] != vehicle_number:

            blocking_vehicle = (
                self.app.parked_vehicles.pop()
            )

            self.app.temporary_vehicles.append(
                blocking_vehicle
            )

            relocated_count += 1

        # Target vehicle ab Stack ke top par hai

        departed_vehicle = (
            self.app.parked_vehicles.pop()
        )

        # Blocking vehicles ko original order mein restore karo

        while self.app.temporary_vehicles:

            restored_vehicle = (
                self.app.temporary_vehicles.pop()
            )

            self.app.parked_vehicles.append(
                restored_vehicle
            )

        # Waiting queue se next vehicle admit karo

        admitted_vehicle = (
            self.admit_waiting_vehicle()
        )

        message = (
            f"{departed_vehicle} departed. "
            f"Relocated: {relocated_count}."
        )

        if admitted_vehicle:

            message += (
                f" {admitted_vehicle} admitted."
            )

        return True, message


    # ======================================
    # 8. GENERATE UNIQUE SIMULATION NUMBER
    # ======================================

    def generate_vehicle_number(self):

        while True:

            vehicle_number = (
                f"KHI-{self.app.next_vehicle_id}"
            )

            self.app.next_vehicle_id += 1

            if not self.vehicle_exists(vehicle_number):

                return vehicle_number
