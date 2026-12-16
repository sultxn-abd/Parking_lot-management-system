
# ==========================================
# PARKSIM - PARKING LOT MANAGEMENT SYSTEM
# MODULE: ANIMATED GRAPHICAL INTERFACE
# VERSION: S1.8
# ==========================================

import tkinter as tk
import math

from tkinter import messagebox

from gui import (
    ParkingApp,
    PARKING_CAPACITY,
    DARK_PANEL,
    PANEL_COLOR,
    WHITE,
    GRAY,
    GREEN,
    RED,
    YELLOW,
    ORANGE
)

from animation_engine import AnimationEngine


APP_VERSION = "S1.8"

# ==========================================
# 1. ANIMATED APPLICATION CLASS
# ==========================================

class AnimatedParkingApp(ParkingApp):

    def __init__(self, root):

        self.animation_busy = False

        self.animation_reserved = 0

        self.animation = AnimationEngine(self)

        self.speed_variable = tk.StringVar(
            master=root,
            value="Normal"
        )

        super().__init__(root)

        self.root.title(
            "PARKSIM S1.8 | Parking Lot Management System"
        )

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close_application
        )


    # ======================================
    # 2. RESERVED PARKING CAPACITY
    # ======================================

    @property
    def total_occupied(self):

        return (
            self.parked_count
            + self.temporary_count
            + self.animation_reserved
        )


    # ======================================
    # 3. ANIMATION SPEED CONTROLS
    # ======================================

    def create_operator_panel(self):

        super().create_operator_panel()
        # Connect vehicle search functionality

        self.operator_buttons[
            "FIND VEHICLE"
        ].configure(
            command=self.find_vehicle
        )

        # Remove unnecessary Algorithm Mode
        # Keep widget reference for inherited controls

        self.operator_buttons[
            "ALGORITHM MODE"
        ].pack_forget()

        panel = self.vehicle_entry.master

        self.create_separator(panel)

        tk.Label(
            panel,
            text="ANIMATION SPEED",
            font=("Segoe UI", 9, "bold"),
            bg=DARK_PANEL,
            fg=YELLOW
        ).pack()

        self.speed_menu = tk.OptionMenu(
            panel,
            self.speed_variable,
            "Slow",
            "Normal",
            "Fast",
            command=self.animation.set_speed
        )

        self.speed_menu.configure(
            bg=PANEL_COLOR,
            fg=WHITE,
            relief="flat",
            highlightthickness=0,
            font=("Segoe UI", 9)
        )

        self.speed_menu["menu"].configure(
            bg=PANEL_COLOR,
            fg=WHITE
        )

        self.speed_menu.pack(
            fill="x",
            padx=12,
            pady=2
        )


    # ======================================
    # 4. UPDATED ACTIVITY LOG
    # ======================================

    def create_activity_log(self):

        super().create_activity_log()

        log_frame = self.log_label.master

        for widget in log_frame.winfo_children():

            if isinstance(widget, tk.Label):

                if widget.cget("text") == "S1.5":

                    widget.configure(
                        text=APP_VERSION
                    )


    # ======================================
    # 5. BUTTON LOCKING
    # ======================================

    
    def update_button_states(self):

        super().update_button_states()

        if self.animation_busy:

            # Disable controls during animation
            for button in self.operator_buttons.values():
                button.configure(state=tk.DISABLED)

            for button in self.simulation_buttons.values():
                button.configure(state=tk.DISABLED)

            self.vehicle_entry.configure(state=tk.DISABLED)
            self.speed_menu.configure(state=tk.DISABLED)

        else:

            # Enable search during temporary relocation
            self.vehicle_entry.configure(state=tk.NORMAL)

            self.operator_buttons["FIND VEHICLE"].configure(
                state=tk.NORMAL
            )

            self.operator_buttons["PARKING HISTORY"].configure(
                state=tk.NORMAL
            )

            self.simulation_buttons["Reset Simulation"].configure(
                state=tk.NORMAL
            )

            self.speed_menu.configure(state=tk.NORMAL)

            self.operator_buttons["- REMOVE VEHICLE"].configure(
                state=tk.NORMAL if (self.parked_vehicles or self.temporary_vehicles or self.waiting_vehicles) else tk.DISABLED
            )

            # Restore controls must remain available after relocation.
            for name in ("Restore Top Vehicle", "Restore All Vehicles"):
                self.simulation_buttons[name].configure(
                    state=tk.NORMAL if self.temporary_vehicles else tk.DISABLED
                )



    # ======================================
    # 6. DASHBOARD STATUS
    # ======================================

    def refresh_dashboard(self):

        super().refresh_dashboard()

        if self.animation_busy:

            self.facility_status.configure(
                text="OPERATION IN PROGRESS",
                fg=ORANGE
            )


    # ======================================
    # 7. START AND FINISH OPERATIONS
    # ======================================

    def start_operation(self):

        if self.animation_busy:

            return False

        self.animation_busy = True

        self.refresh_dashboard()

        return True


    def finish_operation(self, message):

        self.animation_busy = False

        self.animation_reserved = 0

        self.animation.moving_vehicle = None

        self.vehicle_number.set("")

        self.write_log(message)

        self.refresh_dashboard()

        if not self.relocation_active:

            self.vehicle_entry.focus_set()


    # ======================================
    # 8. DRAW ANIMATED PARKING MAP
    # ======================================

    def draw_parking_map(self, event=None):

        super().draw_parking_map(event)

        if (
            self.canvas.winfo_width() >= 100
            and self.canvas.winfo_height() >= 100
        ):

            self.animation.draw_moving_vehicle()


    # ======================================
    # 9. ANIMATED GATE DRAWING
    # ======================================

    def draw_exit_gate(self):

        if self.animation_busy:

            status = "VEHICLE MOVEMENT IN PROGRESS"
            color = ORANGE

        elif self.relocation_active:

            status = "GATE LOCKED - RELOCATION ACTIVE"
            color = ORANGE

        elif self.total_occupied >= self.capacity:

            status = "ENTRY FULL - EXIT AVAILABLE"
            color = RED

        else:

            status = "ENTRY / EXIT GATE READY"
            color = GREEN

        self.rectangle(
            20, 465, 780, 493,
            fill="#253238",
            outline=color
        )

        self.rectangle(
            30, 470, 39, 488,
            fill=YELLOW,
            outline=""
        )

        # Barrier ka angle calculate karna

        angle = (
            self.animation.gate_progress
            * math.pi / 2
        )

        start_x = 39
        start_y = 480

        length = 90

        for index in range(8):

            distance_1 = length * index / 8

            distance_2 = length * (
                index + 1
            ) / 8

            x1 = start_x + (
                distance_1 * math.cos(angle)
            )

            y1 = start_y - (
                distance_1 * math.sin(angle)
            )

            x2 = start_x + (
                distance_2 * math.cos(angle)
            )

            y2 = start_y - (
                distance_2 * math.sin(angle)
            )

            self.line(
                x1, y1, x2, y2,
                fill=(
                    RED if index % 2 == 0
                    else WHITE
                ),
                width=5
            )

        self.text(
            450, 479,
            status,
            color, 10, True
        )


    # ======================================
    # 10. VEHICLE SELECTION PROTECTION
    # ======================================

    def select_vehicle(self, vehicle_number):

        if self.animation_busy:
            return

        self.vehicle_number.set(vehicle_number)

        self.write_log(
            f"Selected vehicle: {vehicle_number}"
        )

        self.vehicle_entry.focus_set()


    # ======================================
    # 11. MANUAL PARKING REQUEST
    # ======================================

    def manual_park_vehicle(self):

        self.request_arrival(
            self.vehicle_number.get()
        )


    # ======================================
    # 12. SIMULATED ARRIVAL
    # ======================================

    def simulate_arrival(self):

        if (
            self.animation_busy
            or self.relocation_active
        ):

            return

        vehicle = (
            self.operator.generate_vehicle_number()
        )

        self.request_arrival(vehicle)


    # ======================================
    # 13. ANIMATED VEHICLE ARRIVAL
    # ======================================

    def request_arrival(self, vehicle):

        if (
            self.animation_busy
            or self.relocation_active
        ):

            return

        vehicle = self.operator.normalize_number(
            vehicle
        )

        valid, message = (
            self.operator.validate_number(vehicle)
        )

        if not valid:

            self.write_log(message)

            messagebox.showwarning(
                "PARKSIM",
                message
            )

            return

        if self.operator.vehicle_exists(vehicle):

            message = (
                f"{vehicle} already exists."
            )

            self.write_log(message)

            messagebox.showwarning(
                "PARKSIM",
                message
            )

            return

        self.start_operation()

        if self.total_occupied >= self.capacity:

            self.animate_waiting_arrival(vehicle)

        else:

            self.animation_reserved = 1

            self.refresh_dashboard()

            self.write_log(
                f"Opening gate for {vehicle}."
            )

            self.animation.animate_gate(
                True,
                lambda: self.animate_parking(vehicle)
            )


    # ======================================
    # 14. MOVE ARRIVING VEHICLE INTO PARKING
    # ======================================

    def animate_parking(self, vehicle):

        destination = (
            self.animation.slot_position(
                "main",
                self.parked_count
            )
        )

        self.write_log(
            f"PUSH MAIN: Parking {vehicle}."
        )

        def parked():

            self.animation_reserved = 0

            self.parked_vehicles.append(vehicle)

            self.refresh_dashboard()

            self.animation.animate_gate(
                False,
                lambda: self.finish_operation(
                    f"{vehicle} parked successfully."
                )
            )

        self.animation.move_vehicle(
            vehicle,
            (800, 58),
            destination,
            parked
        )


    # ======================================
    # 15. WAITING QUEUE ARRIVAL
    # ======================================

    def animate_waiting_arrival(self, vehicle):

        index = self.waiting_count

        self.write_log(
            f"ENQUEUE: {vehicle}."
        )

        def queued():

            self.waiting_vehicles.append(vehicle)

            self.finish_operation(
                f"{vehicle} joined waiting queue. "
                f"Position: {self.waiting_count}"
            )

        if index >= 5:

            # Visible queue full ho to overflow mein add

            queued()

            return

        destination = (
            self.animation.slot_position(
                "waiting",
                index
            )
        )

        self.animation.move_vehicle(
            vehicle,
            (800, 371),
            destination,
            queued
        )


    # ======================================
    # 16. MANUAL REMOVAL REQUEST
    # ======================================

    def manual_remove_vehicle(self):

        if self.animation_busy:

            return

        vehicle = self.operator.normalize_number(
            self.vehicle_number.get()
        )

        valid, message = (
            self.operator.validate_number(vehicle)
        )

        if not valid:

            self.write_log(message)

            messagebox.showwarning(
                "PARKSIM",
                message
            )

            return

        if not (self.operator.vehicle_exists(vehicle) or vehicle in self.temporary_vehicles):

            message = f"{vehicle} was not found."

            self.write_log(message)

            messagebox.showwarning(
                "PARKSIM",
                message
            )

            return

        confirmed = messagebox.askyesno(
            "PARKSIM - Confirm Removal",
            f"Do you want to remove {vehicle}?"
        )

        if not confirmed:

            self.write_log(
                "Vehicle removal cancelled."
            )

            return

        self.request_departure(vehicle)


    # ======================================
    # 17. SIMULATED DEPARTURE
    # ======================================

    def simulate_departure(self):

        if (
            self.animation_busy
            or self.relocation_active
        ):

            return

        if not self.parked_vehicles:

            self.write_log(
                "No parked vehicles."
            )

            return

        self.request_departure(
            self.parked_vehicles[-1]
        )


    # ======================================
    # 18. START VEHICLE DEPARTURE
    # ======================================

    def request_departure(self, vehicle):

        if self.animation_busy:

            return

        # Waiting vehicle cancellation

        if vehicle in self.waiting_vehicles:

            self.waiting_vehicles.remove(vehicle)
            message = f"{vehicle} removed from waiting queue."

            self.vehicle_number.set("")

            self.write_log(message)

            self.refresh_dashboard()

            return

        if vehicle not in self.parked_vehicles and vehicle not in self.temporary_vehicles:

            self.write_log(
                f"{vehicle} was not found."
            )

            return

        self.start_operation()

        self.departing_vehicle = vehicle

        self.relocated_count = 0

        self.admitted_vehicle = None

        self.write_log(
            f"Preparing departure: {vehicle}."
        )

        self.animation.animate_gate(
            True,
            self.depart_from_temporary if vehicle in self.temporary_vehicles
            else self.relocate_blocking_vehicles
        )


    # ======================================
    # 19. RELOCATE BLOCKING VEHICLES
    # ======================================

    def depart_from_temporary(self):
        # Pop temporary Stack in LIFO order, restoring blockers to main.
        source = self.animation.slot_position("temporary", self.temporary_count - 1)
        vehicle = self.temporary_vehicles.pop()
        self.animation_reserved = 1
        self.refresh_dashboard()

        if vehicle == self.departing_vehicle:
            self.write_log(f"POP TEMP: {vehicle} departing.")

            def departed():
                self.animation_reserved = 0
                self.refresh_dashboard()
                self.restore_blocking_vehicles()

            self.animation.move_vehicle(vehicle, source, (800, 58), departed)
        else:
            destination = self.animation.slot_position("main", self.parked_count)
            self.relocated_count += 1
            self.write_log(f"POP TEMP / PUSH MAIN: {vehicle}")

            def restored():
                self.animation_reserved = 0
                self.parked_vehicles.append(vehicle)
                self.refresh_dashboard()
                self.depart_from_temporary()

            self.animation.move_vehicle(vehicle, source, destination, restored)


    def relocate_blocking_vehicles(self):

        target = self.departing_vehicle

        if self.parked_vehicles[-1] == target:

            self.animate_departure()

            return

        source = self.animation.slot_position(
            "main",
            self.parked_count - 1
        )

        destination = self.animation.slot_position(
            "temporary",
            self.temporary_count
        )

        vehicle = self.parked_vehicles.pop()

        self.animation_reserved = 1

        self.relocated_count += 1

        self.write_log(
            f"POP MAIN / PUSH TEMP: {vehicle}"
        )

        self.refresh_dashboard()

        def relocated():

            self.animation_reserved = 0

            self.temporary_vehicles.append(vehicle)

            self.refresh_dashboard()

            self.root.after(
                100,
                self.relocate_blocking_vehicles
            )

        self.animation.move_vehicle(
            vehicle,
            source,
            destination,
            relocated
        )


    # ======================================
    # 20. ANIMATE TARGET VEHICLE DEPARTURE
    # ======================================

    def animate_departure(self):

        source = self.animation.slot_position(
            "main",
            self.parked_count - 1
        )

        vehicle = self.parked_vehicles.pop()

        self.animation_reserved = 1

        self.write_log(
            f"POP MAIN: {vehicle} departing."
        )

        self.refresh_dashboard()

        def departed():

            self.animation_reserved = 0

            self.refresh_dashboard()

            self.root.after(
                100,
                self.restore_blocking_vehicles
            )

        self.animation.move_vehicle(
            vehicle,
            source,
            (800, 58),
            departed
        )


    # ======================================
    # 21. RESTORE BLOCKING VEHICLES
    # ======================================

    def restore_blocking_vehicles(self):

        if not self.temporary_vehicles:

            self.animate_waiting_admission()

            return

        source = self.animation.slot_position(
            "temporary",
            self.temporary_count - 1
        )

        destination = self.animation.slot_position(
            "main",
            self.parked_count
        )

        vehicle = self.temporary_vehicles.pop()

        self.animation_reserved = 1

        self.write_log(
            f"POP TEMP / PUSH MAIN: {vehicle}"
        )

        self.refresh_dashboard()

        def restored():

            self.animation_reserved = 0

            self.parked_vehicles.append(vehicle)

            self.refresh_dashboard()

            self.root.after(
                100,
                self.restore_blocking_vehicles
            )

        self.animation.move_vehicle(
            vehicle,
            source,
            destination,
            restored
        )


    # ======================================
    # 22. FIFO WAITING VEHICLE ADMISSION
    # ======================================

    def animate_waiting_admission(self):

        if (
            not self.waiting_vehicles
            or self.total_occupied >= self.capacity
        ):

            self.complete_departure()

            return

        source = self.animation.slot_position(
            "waiting", 0
        )

        destination = self.animation.slot_position(
            "main",
            self.parked_count
        )

        vehicle = self.waiting_vehicles.pop(0)

        self.animation_reserved = 1

        self.admitted_vehicle = vehicle

        self.write_log(
            f"DEQUEUE / PUSH MAIN: {vehicle}"
        )

        self.refresh_dashboard()

        def admitted():

            self.animation_reserved = 0

            self.parked_vehicles.append(vehicle)

            self.refresh_dashboard()

            self.complete_departure()

        self.animation.move_vehicle(
            vehicle,
            source,
            destination,
            admitted
        )


    # ======================================
    # 23. COMPLETE DEPARTURE OPERATION
    # ======================================

    def complete_departure(self):

        message = (
            f"{self.departing_vehicle} departed. "
            f"Relocated: {self.relocated_count}."
        )

        if self.admitted_vehicle:

            message += (
                f" {self.admitted_vehicle} admitted."
            )

        self.animation.animate_gate(
            False,
            lambda: self.finish_operation(message)
        )


    # ======================================
    # 24. ANIMATED MANUAL RELOCATION
    # ======================================

    def move_to_temporary(self):

        if (
            self.animation_busy
            or not self.parked_vehicles
        ):

            return

        self.start_operation()

        source = self.animation.slot_position(
            "main",
            self.parked_count - 1
        )

        destination = self.animation.slot_position(
            "temporary",
            self.temporary_count
        )

        vehicle = self.parked_vehicles.pop()

        self.animation_reserved = 1

        self.write_log(
            f"POP MAIN / PUSH TEMP: {vehicle}"
        )

        self.refresh_dashboard()

        def relocated():

            self.animation_reserved = 0

            self.temporary_vehicles.append(vehicle)

            self.finish_operation(
                f"{vehicle} temporarily relocated."
            )

        self.animation.move_vehicle(
            vehicle,
            source,
            destination,
            relocated
        )


    # ======================================
    # 25. ANIMATED MANUAL RESTORATION
    # ======================================

    def restore_vehicle(self):

        if (
            self.animation_busy
            or not self.temporary_vehicles
        ):

            return

        self.start_operation()

        self.restore_demo_vehicle(False)


    def restore_all_vehicles(self):

        if (
            self.animation_busy
            or not self.temporary_vehicles
        ):

            return

        self.start_operation()

        self.restore_demo_vehicle(True)


    def restore_demo_vehicle(self, restore_all):

        if not self.temporary_vehicles:

            self.finish_operation(
                "All temporary vehicles restored."
            )

            return

        source = self.animation.slot_position(
            "temporary",
            self.temporary_count - 1
        )

        destination = self.animation.slot_position(
            "main",
            self.parked_count
        )

        vehicle = self.temporary_vehicles.pop()

        self.animation_reserved = 1

        self.write_log(
            f"POP TEMP / PUSH MAIN: {vehicle}"
        )

        self.refresh_dashboard()

        def restored():

            self.animation_reserved = 0

            self.parked_vehicles.append(vehicle)

            self.refresh_dashboard()

            if restore_all:

                self.root.after(
                    100,
                    lambda: self.restore_demo_vehicle(
                        True
                    )
                )

            else:

                self.finish_operation(
                    f"{vehicle} restored."
                )

        self.animation.move_vehicle(
            vehicle,
            source,
            destination,
            restored
        )


    # ======================================
    # 26. RESET AND DEMO PROTECTION
    # ======================================

    def reset_simulation(self):

        if self.animation_busy:

            return

        super().reset_simulation()


    def load_demo(self):

        if self.animation_busy:

            return

        super().load_demo()
    
    # ======================================
    # VEHICLE SEARCH FUNCTIONALITY
    # ======================================

    def find_vehicle(self):

        if self.animation_busy:
            return

        vehicle = self.operator.normalize_number(
            self.vehicle_number.get()
        )

        valid, message = (
            self.operator.validate_number(vehicle)
        )

        if not valid:

            messagebox.showwarning(
                "PARKSIM - Vehicle Search",
                message
            )

            return

        # Search main parking Stack

        if vehicle in self.parked_vehicles:

            index = self.parked_vehicles.index(vehicle)

            location = "Main Parking Stack"
            position = f"P{index + 1:02d}"
            status = "Parked"

        # Search waiting Queue

        elif vehicle in self.waiting_vehicles:

            index = self.waiting_vehicles.index(vehicle)

            location = "Waiting Queue"
            position = str(index + 1)
            status = "Waiting"

        # Search temporary relocation Stack

        elif vehicle in self.temporary_vehicles:

            index = self.temporary_vehicles.index(vehicle)

            location = "Temporary Stack"
            position = f"T{index + 1:02d}"
            status = "Temporarily relocated"

        else:

            self.write_log(
                f"Vehicle not found: {vehicle}"
            )

            messagebox.showwarning(
                "PARKSIM - Vehicle Search",
                f"Vehicle {vehicle} was not found."
            )

            return

        # Display vehicle information

        information = (
            f"Vehicle Number: {vehicle}\n\n"
            f"Status: {status}\n"
            f"Location: {location}\n"
            f"Position: {position}"
        )

        self.write_log(
            f"Vehicle found: {vehicle} | {location}"
        )

        messagebox.showinfo(
            "PARKSIM - Vehicle Information",
            information
        )



    # ======================================
    # 27. SAFE APPLICATION CLOSING
    # ======================================

    def close_application(self):

        if self.animation_busy:

            messagebox.showwarning(
                "PARKSIM",
                "Please wait for the current "
                "operation to finish."
            )

            return

        self.root.destroy()


# ==========================================
# 28. APPLICATION LAUNCH
# ==========================================

def run_gui():

    root = tk.Tk()

    AnimatedParkingApp(root)

    root.mainloop()


if __name__ == "__main__":

    run_gui()
