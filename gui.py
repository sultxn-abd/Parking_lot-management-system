
# ==========================================
# PARKSIM - PARKING LOT MANAGEMENT SYSTEM
# MODULE: GRAPHICAL USER INTERFACE
# VERSION: S1.5
# ==========================================

import tkinter as tk

from tkinter import messagebox
from datetime import datetime
from vehicle_graphics import draw_vehicle
from operator_controls import VehicleOperator


# ==========================================
# 1. APPLICATION CONFIGURATION
# ==========================================

APP_VERSION = "S1.5"
PARKING_CAPACITY = 5

BACKGROUND = "#20262A"
DARK_PANEL = "#15191C"
PANEL_COLOR = "#30383D"
ASPHALT = "#41494E"
SLOT_COLOR = "#30373B"

YELLOW = "#FACC15"
GREEN = "#86EFAC"
RED = "#F87171"
ORANGE = "#FDBA74"
WHITE = "#F8FAFC"
GRAY = "#A1A1AA"


# ==========================================
# 2. MAIN APPLICATION CLASS
# ==========================================

class ParkingApp:

    def __init__(self, root):

        self.root = root

        self.root.title(
            "PARKSIM | Parking Lot Management System"
        )

        self.root.geometry("1280x800")
        self.root.minsize(1000, 700)
        self.root.configure(bg=BACKGROUND)

        self.capacity = PARKING_CAPACITY

        # Temporary simulation records

        self.parked_vehicles = []
        self.waiting_vehicles = []
        self.temporary_vehicles = []

        self.next_vehicle_id = 101

        self.vehicle_number = tk.StringVar()

        self.log_message = tk.StringVar(
            value="PARKSIM initialized. Operator ready."
        )

        self.stat_labels = {}
        self.simulation_buttons = {}
        self.operator_buttons = {}

        # Vehicle operation module connect karna

        self.operator = VehicleOperator(self)

        self.create_header()
        self.create_statistics()
        self.create_occupancy_bar()
        self.create_activity_log()
        self.create_workspace()
        self.create_operator_panel()
        self.create_parking_canvas()

        self.refresh_dashboard()


    # ======================================
    # 3. VEHICLE COUNT PROPERTIES
    # ======================================

    @property
    def parked_count(self):

        return len(self.parked_vehicles)


    @property
    def waiting_count(self):

        return len(self.waiting_vehicles)


    @property
    def temporary_count(self):

        return len(self.temporary_vehicles)


    @property
    def total_occupied(self):

        return (
            self.parked_count +
            self.temporary_count
        )


    @property
    def relocation_active(self):

        return self.temporary_count > 0


    # ======================================
    # 4. APPLICATION HEADER
    # ======================================

    def create_header(self):

        header = tk.Frame(
            self.root,
            bg=DARK_PANEL,
            height=65
        )

        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="PARKSIM",
            font=("Segoe UI", 30, "bold"),
            bg=DARK_PANEL,
            fg=YELLOW
        ).pack(
            side="left",
            padx=(22, 18)
        )

        title_area = tk.Frame(
            header,
            bg=DARK_PANEL
        )

        title_area.pack(side="left")

        tk.Label(
            title_area,
            text="PARKING LOT MANAGEMENT SYSTEM",
            font=("Segoe UI", 12, "bold"),
            bg=DARK_PANEL,
            fg=WHITE
        ).pack(anchor="w")

        tk.Label(
            title_area,
            text="SMIU | Data Structures Lab Project",
            font=("Segoe UI", 10),
            bg=DARK_PANEL,
            fg=GRAY
        ).pack(anchor="w")

        self.facility_status = tk.Label(
            header,
            text="SPACES AVAILABLE",
            font=("Segoe UI", 11, "bold"),
            bg=DARK_PANEL,
            fg=GREEN
        )

        self.facility_status.pack(
            side="right",
            padx=20
        )


    # ======================================
    # 5. STATISTICS CARDS
    # ======================================

    def create_statistics(self):

        statistics = tk.Frame(
            self.root,
            bg=BACKGROUND
        )

        statistics.pack(
            fill="x",
            padx=18,
            pady=(10, 8)
        )

        cards = [
            ("CAPACITY", self.capacity, WHITE),
            ("PARKED", 0, GREEN),
            ("AVAILABLE", self.capacity, GREEN),
            ("WAITING", 0, ORANGE),
            ("TEMPORARY", 0, YELLOW)
        ]

        for index, (title, value, color) in enumerate(cards):

            statistics.columnconfigure(
                index,
                weight=1,
                uniform="statistics"
            )

            card = tk.Frame(
                statistics,
                bg=PANEL_COLOR,
                height=68,
                highlightbackground="#485158",
                highlightthickness=1
            )

            card.grid(
                row=0,
                column=index,
                sticky="nsew",
                padx=5
            )

            card.pack_propagate(False)

            tk.Label(
                card,
                text=title,
                font=("Segoe UI", 9, "bold"),
                bg=PANEL_COLOR,
                fg=GRAY
            ).pack(
                anchor="w",
                padx=12,
                pady=(4, 0)
            )

            value_label = tk.Label(
                card,
                text=f"{value:02d}",
                font=("Segoe UI", 23, "bold"),
                bg=PANEL_COLOR,
                fg=color
            )

            value_label.pack(
                anchor="w",
                padx=12
            )

            self.stat_labels[title] = value_label


    # ======================================
    # 6. OCCUPANCY PROGRESS BAR
    # ======================================

    def create_occupancy_bar(self):

        panel = tk.Frame(
            self.root,
            bg=PANEL_COLOR
        )

        panel.pack(
            fill="x",
            padx=23,
            pady=(0, 10)
        )

        heading = tk.Frame(
            panel,
            bg=PANEL_COLOR
        )

        heading.pack(
            fill="x",
            padx=12,
            pady=(4, 0)
        )

        tk.Label(
            heading,
            text="PARKING OCCUPANCY (INCLUDING RESERVED)",
            font=("Segoe UI", 9, "bold"),
            bg=PANEL_COLOR,
            fg=GRAY
        ).pack(side="left")

        self.occupancy_label = tk.Label(
            heading,
            text="0%",
            font=("Segoe UI", 11, "bold"),
            bg=PANEL_COLOR,
            fg=GREEN
        )

        self.occupancy_label.pack(side="right")

        self.occupancy_canvas = tk.Canvas(
            panel,
            height=10,
            bg="#485158",
            highlightthickness=0
        )

        self.occupancy_canvas.pack(
            fill="x",
            padx=12,
            pady=(4, 8)
        )

        self.occupancy_canvas.bind(
            "<Configure>",
            self.draw_occupancy_bar
        )


    # ======================================
    # 7. OCCUPANCY CALCULATIONS
    # ======================================

    def get_occupancy(self):

        if self.capacity == 0:

            return 0

        return (
            self.total_occupied / self.capacity
        ) * 100


    def get_occupancy_color(self):

        percentage = self.get_occupancy()

        if percentage >= 100:

            return RED

        elif percentage >= 60:

            return YELLOW

        return GREEN


    def draw_occupancy_bar(self, event=None):

        self.occupancy_canvas.delete("all")

        width = self.occupancy_canvas.winfo_width()
        height = self.occupancy_canvas.winfo_height()

        filled_width = (
            width * self.get_occupancy() / 100
        )

        if filled_width > 0:

            self.occupancy_canvas.create_rectangle(
                0, 0,
                filled_width, height,
                fill=self.get_occupancy_color(),
                outline=""
            )


    # ======================================
    # 8. DASHBOARD REFRESH
    # ======================================

    def refresh_dashboard(self):

        available = self.capacity - self.total_occupied

        values = {
            "CAPACITY": self.capacity,
            "PARKED": self.parked_count,
            "AVAILABLE": available,
            "WAITING": self.waiting_count,
            "TEMPORARY": self.temporary_count
        }

        for title, value in values.items():

            self.stat_labels[title].configure(
                text=f"{value:02d}"
            )

        self.stat_labels["AVAILABLE"].configure(
            fg=RED if available == 0 else GREEN
        )

        self.occupancy_label.configure(
            text=f"{self.get_occupancy():.0f}%",
            fg=self.get_occupancy_color()
        )

        if self.relocation_active:

            self.facility_status.configure(
                text="RELOCATION ACTIVE",
                fg=ORANGE
            )

        elif available == 0:

            self.facility_status.configure(
                text="PARKING FULL",
                fg=RED
            )

        else:

            self.facility_status.configure(
                text="SPACES AVAILABLE",
                fg=GREEN
            )

        self.update_button_states()
        self.draw_occupancy_bar()
        self.draw_parking_map()


    # ======================================
    # 9. MAIN WORKSPACE
    # ======================================

    def create_workspace(self):

        self.workspace = tk.Frame(
            self.root,
            bg=BACKGROUND
        )

        self.workspace.pack(
            fill="both",
            expand=True,
            padx=23,
            pady=(0, 10)
        )


    # ======================================
    # 10. OPERATOR PANEL
    # ======================================

    def create_operator_panel(self):

        panel = tk.Frame(
            self.workspace,
            bg=DARK_PANEL,
            width=230
        )

        panel.pack(
            side="right",
            fill="y",
            padx=(12, 0)
        )

        panel.pack_propagate(False)

        tk.Label(
            panel,
            text="OPERATOR PANEL",
            font=("Segoe UI", 12, "bold"),
            bg=DARK_PANEL,
            fg=YELLOW
        ).pack(
            anchor="w",
            padx=12,
            pady=(8, 5)
        )

        tk.Label(
            panel,
            text="VEHICLE NUMBER",
            font=("Segoe UI", 9),
            bg=DARK_PANEL,
            fg=GRAY
        ).pack(
            anchor="w",
            padx=12
        )

        self.vehicle_entry = tk.Entry(
            panel,
            textvariable=self.vehicle_number,
            font=("Segoe UI", 12, "bold"),
            bg=PANEL_COLOR,
            fg=WHITE,
            insertbackground=WHITE,
            relief="flat",
            justify="center"
        )

        self.vehicle_entry.pack(
            fill="x",
            ipady=3,
            padx=12,
            pady=(3, 5)
        )

        # Enter key se bhi vehicle park kar sakte hain

        self.vehicle_entry.bind(
            "<Return>",
            lambda event: self.manual_park_vehicle()
        )

        buttons = [
            (
                "+ PARK VEHICLE",
                YELLOW,
                DARK_PANEL,
                self.manual_park_vehicle
            ),
            (
                "- REMOVE VEHICLE",
                "#934C39",
                WHITE,
                self.manual_remove_vehicle
            ),
            (
                "FIND VEHICLE",
                PANEL_COLOR,
                WHITE,
                lambda: self.feature_placeholder(
                    "FIND VEHICLE"
                )
            ),
            (
                "PARKING HISTORY",
                PANEL_COLOR,
                WHITE,
                lambda: self.feature_placeholder(
                    "PARKING HISTORY"
                )
            ),
            (
                "ALGORITHM MODE",
                PANEL_COLOR,
                WHITE,
                lambda: self.feature_placeholder(
                    "ALGORITHM MODE"
                )
            )
        ]

        for title, background, foreground, command in buttons:

            button = tk.Button(
                panel,
                text=title,
                font=("Segoe UI", 9, "bold"),
                bg=background,
                fg=foreground,
                disabledforeground="#6B7280",
                relief="flat",
                cursor="hand2",
                pady=1,
                command=command
            )

            button.pack(
                fill="x",
                padx=12,
                pady=1
            )

            self.operator_buttons[title] = button

        self.create_separator(panel)

        tk.Label(
            panel,
            text="SIMULATION MODE",
            font=("Segoe UI", 9, "bold"),
            bg=DARK_PANEL,
            fg=ORANGE
        ).pack()

        simulation_controls = [
            ("Simulate Arrival", self.simulate_arrival),
            ("Simulate Departure", self.simulate_departure),
            ("Load Demo Vehicles", self.load_demo),
            ("Reset Simulation", self.reset_simulation)
        ]

        for title, function in simulation_controls:

            self.create_simulation_button(
                panel, title, function
            )

        self.create_separator(panel)

        tk.Label(
            panel,
            text="RELOCATION DEMO",
            font=("Segoe UI", 9, "bold"),
            bg=DARK_PANEL,
            fg=YELLOW
        ).pack()

        relocation_controls = [
            ("Move Top to Temporary", self.move_to_temporary),
            ("Restore Top Vehicle", self.restore_vehicle),
            ("Restore All Vehicles", self.restore_all_vehicles)
        ]

        for title, function in relocation_controls:

            self.create_simulation_button(
                panel, title, function
            )


    # ======================================
    # 11. OPERATOR PANEL HELPERS
    # ======================================

    def create_separator(self, parent):

        tk.Frame(
            parent,
            bg="#485158",
            height=1
        ).pack(
            fill="x",
            padx=12,
            pady=4
        )


    def create_simulation_button(
        self, parent, title, function
    ):

        button = tk.Button(
            parent,
            text=title,
            font=("Segoe UI", 9),
            bg=PANEL_COLOR,
            fg=WHITE,
            disabledforeground="#6B7280",
            relief="flat",
            cursor="hand2",
            pady=0,
            command=function
        )

        button.pack(
            fill="x",
            padx=12,
            pady=1
        )

        self.simulation_buttons[title] = button


    # ======================================
    # 12. BUTTON STATE MANAGEMENT
    # ======================================

    def update_button_states(self):

        normal_state = (
            tk.DISABLED
            if self.relocation_active
            else tk.NORMAL
        )

        for title in [
            "Simulate Arrival",
            "Simulate Departure",
            "Load Demo Vehicles"
        ]:

            self.simulation_buttons[title].configure(
                state=normal_state
            )

        for title in [
            "+ PARK VEHICLE",
            "- REMOVE VEHICLE"
        ]:

            self.operator_buttons[title].configure(
                state=normal_state
            )

        self.vehicle_entry.configure(
            state=normal_state
        )

        self.simulation_buttons[
            "Move Top to Temporary"
        ].configure(
            state=(
                tk.NORMAL
                if self.parked_count > 0
                else tk.DISABLED
            )
        )

        restore_state = (
            tk.NORMAL
            if self.temporary_count > 0
            else tk.DISABLED
        )

        self.simulation_buttons[
            "Restore Top Vehicle"
        ].configure(state=restore_state)

        self.simulation_buttons[
            "Restore All Vehicles"
        ].configure(state=restore_state)


    # ======================================
    # 13. MANUAL VEHICLE PARKING
    # ======================================

    def manual_park_vehicle(self):

        vehicle = self.vehicle_number.get()

        success, message = (
            self.operator.park_vehicle(vehicle)
        )

        self.write_log(message)

        if success:

            self.vehicle_number.set("")
            self.refresh_dashboard()
            self.vehicle_entry.focus_set()

        else:

            messagebox.showwarning(
                "PARKSIM - Parking Request",
                message
            )


    # ======================================
    # 14. MANUAL VEHICLE REMOVAL
    # ======================================

    def manual_remove_vehicle(self):

        vehicle = self.vehicle_number.get()

        vehicle = self.operator.normalize_number(
            vehicle
        )

        valid, message = (
            self.operator.validate_number(vehicle)
        )

        if not valid:

            self.write_log(message)

            messagebox.showwarning(
                "PARKSIM - Invalid Request",
                message
            )

            return

        if self.relocation_active:

            messagebox.showwarning(
                "PARKSIM",
                "Restore temporary vehicles first."
            )

            return

        if not self.operator.vehicle_exists(vehicle):

            message = f"{vehicle} was not found."

            self.write_log(message)

            messagebox.showwarning(
                "PARKSIM - Vehicle Not Found",
                message
            )

            return

        # Permanent removal se pehle confirmation

        confirmed = messagebox.askyesno(
            "PARKSIM - Confirm Removal",
            f"Do you want to remove {vehicle}?"
        )

        if not confirmed:

            self.write_log(
                "Vehicle removal cancelled."
            )

            return

        success, message = (
            self.operator.remove_vehicle(vehicle)
        )

        self.write_log(message)

        if success:

            self.vehicle_number.set("")
            self.refresh_dashboard()

            messagebox.showinfo(
                "PARKSIM - Removal Successful",
                message
            )

            self.vehicle_entry.focus_set()

        else:

            messagebox.showwarning(
                "PARKSIM - Removal Failed",
                message
            )


    # ======================================
    # 15. SIMULATED VEHICLE ARRIVAL
    # ======================================

    def simulate_arrival(self):

        if self.relocation_active:

            self.write_log(
                "Restore temporary vehicles first."
            )

            return

        # Duplicate-free registration generate karna

        vehicle = (
            self.operator.generate_vehicle_number()
        )

        success, message = (
            self.operator.park_vehicle(vehicle)
        )

        self.write_log(
            "SIMULATION: " + message
        )

        self.refresh_dashboard()


    # ======================================
    # 16. SIMULATED VEHICLE DEPARTURE
    # ======================================

    def simulate_departure(self):

        if self.relocation_active:

            self.write_log(
                "Restore temporary vehicles first."
            )

            return

        if self.parked_count == 0:

            self.write_log(
                "SIMULATION: No parked vehicles."
            )

            return

        # Stack ka top vehicle remove karna

        vehicle = self.parked_vehicles[-1]

        success, message = (
            self.operator.remove_vehicle(vehicle)
        )

        self.write_log(
            "SIMULATION: " + message
        )

        self.refresh_dashboard()


    # ======================================
    # 17. MOVE VEHICLE TO TEMPORARY STACK
    # ======================================

    def move_to_temporary(self):

        if self.parked_count == 0:

            self.write_log(
                "No vehicles available for relocation."
            )

            return

        vehicle = self.parked_vehicles.pop()

        self.temporary_vehicles.append(vehicle)

        self.write_log(
            f"POP MAIN / PUSH TEMP: {vehicle}"
        )

        self.refresh_dashboard()


    # ======================================
    # 18. RESTORE TOP TEMPORARY VEHICLE
    # ======================================

    def restore_vehicle(self):

        if self.temporary_count == 0:

            self.write_log(
                "Temporary Stack is empty."
            )

            return

        vehicle = self.temporary_vehicles.pop()

        self.parked_vehicles.append(vehicle)

        self.write_log(
            f"POP TEMP / PUSH MAIN: {vehicle}"
        )

        self.refresh_dashboard()


    # ======================================
    # 19. RESTORE ALL TEMPORARY VEHICLES
    # ======================================

    def restore_all_vehicles(self):

        restored_count = 0

        while self.temporary_count > 0:

            vehicle = self.temporary_vehicles.pop()

            self.parked_vehicles.append(vehicle)

            restored_count += 1

        self.write_log(
            f"Restored {restored_count} temporary vehicle(s)."
        )

        self.refresh_dashboard()


    # ======================================
    # 20. LOAD DEMO DATA
    # ======================================

    def load_demo(self):

        if self.relocation_active:

            return

        if self.parked_count or self.waiting_count:

            confirmed = messagebox.askyesno(
                "PARKSIM - Load Demo",
                "Replace current vehicles with demo data?"
            )

            if not confirmed:

                return

        self.parked_vehicles = [
            "KHI-101",
            "KHI-102",
            "KHI-103",
            "KHI-104",
            "KHI-105"
        ]

        self.waiting_vehicles = [
            "KHI-106",
            "KHI-107"
        ]

        self.temporary_vehicles.clear()

        self.next_vehicle_id = 108

        self.vehicle_number.set("")

        self.write_log(
            "SIMULATION: Demo vehicles loaded."
        )

        self.refresh_dashboard()


    # ======================================
    # 21. RESET SIMULATION
    # ======================================

    def reset_simulation(self):

        if (
            self.parked_count
            or self.waiting_count
            or self.temporary_count
        ):

            confirmed = messagebox.askyesno(
                "PARKSIM - Reset",
                "Clear all vehicle records?"
            )

            if not confirmed:

                return

        self.parked_vehicles.clear()
        self.waiting_vehicles.clear()
        self.temporary_vehicles.clear()

        self.next_vehicle_id = 101

        self.vehicle_number.set("")

        self.write_log(
            "SIMULATION: All parking zones reset."
        )

        self.refresh_dashboard()


    # ======================================
    # 22. PARKING CANVAS
    # ======================================

    def create_parking_canvas(self):

        self.canvas = tk.Canvas(
            self.workspace,
            bg=ASPHALT,
            highlightthickness=0
        )

        self.canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        self.canvas.bind(
            "<Configure>",
            self.draw_parking_map
        )


    def draw_parking_map(self, event=None):

        self.canvas.delete("all")

        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()

        if width < 100 or height < 100:

            return

        self.scale_x = width / 800
        self.scale_y = height / 500

        self.draw_main_parking()
        self.draw_road()
        self.draw_temporary_parking()
        self.draw_waiting_lane()
        self.draw_exit_gate()


    # ======================================
    # 23. DRAWING HELPERS
    # ======================================

    def rectangle(self, x1, y1, x2, y2, **options):

        return self.canvas.create_rectangle(
            x1 * self.scale_x,
            y1 * self.scale_y,
            x2 * self.scale_x,
            y2 * self.scale_y,
            **options
        )


    def line(self, x1, y1, x2, y2, **options):

        return self.canvas.create_line(
            x1 * self.scale_x,
            y1 * self.scale_y,
            x2 * self.scale_x,
            y2 * self.scale_y,
            **options
        )


    def text(
        self, x, y, value,
        color=WHITE, size=11,
        bold=False, anchor="center"
    ):

        weight = "bold" if bold else "normal"

        font_size = max(
            8,
            int(size * min(self.scale_x, self.scale_y))
        )

        return self.canvas.create_text(
            x * self.scale_x,
            y * self.scale_y,
            text=value,
            fill=color,
            font=("Segoe UI", font_size, weight),
            anchor=anchor
        )


    # ======================================
    # 24. REUSABLE GRAPHICAL PARKING SLOT
    # ======================================

    def draw_vehicle_slot(
        self,
        x,
        y,
        slot_name,
        vehicle=None,
        border_color=WHITE,
        empty_text="EMPTY",
        highlighted=False,
        tag="vehicle"
    ):

        slot_width = 144
        slot_height = 88

        self.rectangle(
            x, y,
            x + slot_width,
            y + slot_height,
            fill=(
                "#343B40"
                if vehicle
                else SLOT_COLOR
            ),
            outline=border_color,
            dash=(5, 4),
            width=2 if highlighted else 1
        )

        self.text(
            x + slot_width / 2,
            y + 11,
            slot_name,
            border_color,
            9,
            highlighted
        )

        if vehicle:

            draw_vehicle(
                canvas=self.canvas,
                x=(x + 19) * self.scale_x,
                y=(y + 25) * self.scale_y,
                width=106 * self.scale_x,
                height=35 * self.scale_y,
                vehicle_number=vehicle,
                tag=tag
            )

            # Vehicle par click karne se number select hoga

            self.canvas.tag_bind(
                tag,
                "<Button-1>",
                lambda event, number=vehicle:
                    self.select_vehicle(number)
            )

        else:

            self.text(
                x + slot_width / 2,
                y + 48,
                empty_text,
                GRAY,
                12,
                True
            )


    # ======================================
    # 25. CLICK TO SELECT VEHICLE
    # ======================================

    def select_vehicle(self, vehicle_number):

        self.vehicle_number.set(vehicle_number)

        self.write_log(
            f"Selected vehicle: {vehicle_number}"
        )

        if not self.relocation_active:

            self.vehicle_entry.focus_set()


    # ======================================
    # 26. MAIN PARKING STACK
    # ======================================

    def draw_main_parking(self):

        self.text(
            20, 17,
            "ZONE A - MAIN PARKING STACK (LIFO)",
            YELLOW, 13, True, "w"
        )

        for index in range(self.capacity):

            vehicle = None

            if index < self.parked_count:

                vehicle = self.parked_vehicles[index]

            is_top = (
                vehicle is not None
                and index == self.parked_count - 1
            )

            slot_name = f"P{index + 1:02d}"

            if is_top:

                slot_name += " | TOP"

            self.draw_vehicle_slot(
                x=28 + index * 150,
                y=33,
                slot_name=slot_name,
                vehicle=vehicle,
                border_color=YELLOW if is_top else WHITE,
                empty_text="FREE",
                highlighted=is_top,
                tag=f"main_{index}"
            )

        self.text(
            28, 134,
            "STACK BOTTOM",
            GRAY, 9, False, "w"
        )

        self.text(
            772, 134,
            "GATE SIDE",
            YELLOW, 9, True, "e"
        )


    # ======================================
    # 27. ROAD MARKINGS
    # ======================================

    def draw_road(self):

        self.line(
            20, 153, 780, 153,
            fill=WHITE,
            width=2,
            dash=(18, 12)
        )

        self.line(
            340, 166, 460, 166,
            fill=YELLOW,
            width=2,
            arrow=tk.LAST
        )


    # ======================================
    # 28. TEMPORARY RELOCATION STACK
    # ======================================

    def draw_temporary_parking(self):

        self.text(
            20, 188,
            "ZONE B - TEMPORARY RELOCATION STACK",
            GREEN, 12, True, "w"
        )

        for index in range(self.capacity):

            vehicle = None

            if index < self.temporary_count:

                vehicle = self.temporary_vehicles[index]

            is_top = (
                vehicle is not None
                and index == self.temporary_count - 1
            )

            slot_name = f"T{index + 1:02d}"

            if is_top:

                slot_name += " | TOP"

            self.draw_vehicle_slot(
                x=28 + index * 150,
                y=204,
                slot_name=slot_name,
                vehicle=vehicle,
                border_color=(
                    YELLOW if is_top else GREEN
                ),
                highlighted=is_top,
                tag=f"temporary_{index}"
            )

        if self.temporary_count > 0:

            self.text(
                28, 306,
                f"RELOCATED: {self.temporary_count}",
                GREEN, 9, True, "w"
            )

            self.text(
                772, 306,
                "TOP: " + self.temporary_vehicles[-1],
                YELLOW, 9, True, "e"
            )

        else:

            self.text(
                400, 306,
                "Temporary Stack is empty",
                GRAY, 9
            )


    # ======================================
    # 29. GRAPHICAL WAITING QUEUE
    # ======================================

    def draw_waiting_lane(self):

        self.text(
            20, 330,
            "ZONE C - WAITING QUEUE (FIFO)",
            ORANGE, 12, True, "w"
        )

        for index in range(5):

            vehicle = None

            if index < self.waiting_count:

                vehicle = self.waiting_vehicles[index]

            is_front = (
                index == 0 and vehicle is not None
            )

            is_rear = (
                vehicle is not None
                and index == self.waiting_count - 1
            )

            slot_name = f"Q{index + 1:02d}"

            if is_front and is_rear:

                slot_name = "FRONT / REAR"

            elif is_front:

                slot_name = "FRONT"

            elif is_rear:

                slot_name = "REAR"

            self.draw_vehicle_slot(
                x=28 + index * 150,
                y=346,
                slot_name=slot_name,
                vehicle=vehicle,
                border_color=(
                    YELLOW if is_front else ORANGE
                ),
                highlighted=is_front,
                tag=f"waiting_{index}"
            )

        if self.waiting_count > 0:

            self.text(
                28, 447,
                "FRONT: " + self.waiting_vehicles[0],
                ORANGE, 9, True, "w"
            )

            self.text(
                772, 447,
                "REAR: " + self.waiting_vehicles[-1],
                ORANGE, 9, True, "e"
            )

            if self.waiting_count > 5:

                overflow = self.waiting_count - 5

                self.text(
                    400, 447,
                    f"+{overflow} more waiting",
                    YELLOW, 10, True
                )

        else:

            self.text(
                400, 447,
                "No vehicles waiting",
                GRAY, 9
            )


    # ======================================
    # 30. ENTRY AND EXIT GATE
    # ======================================

    def draw_exit_gate(self):

        if self.relocation_active:

            status = "GATE LOCKED - RELOCATION ACTIVE"
            color = ORANGE

        elif self.total_occupied >= self.capacity:

            status = "ENTRY FULL - EXIT AVAILABLE"
            color = RED

        else:

            status = "ENTRY / EXIT GATE READY"
            color = GREEN

        self.rectangle(
            20, 465,
            780, 493,
            fill="#253238",
            outline=color
        )

        self.rectangle(
            30, 470,
            39, 488,
            fill=YELLOW,
            outline=""
        )

        self.line(
            39, 474, 150, 474,
            fill=WHITE,
            width=5
        )

        for index in range(4):

            x = 45 + index * 25

            self.line(
                x, 474, x + 12, 474,
                fill=RED,
                width=5
            )

        self.text(
            450, 479,
            status,
            color, 10, True
        )


    # ======================================
    # 31. ACTIVITY LOG
    # ======================================

    def create_activity_log(self):

        log = tk.Frame(
            self.root,
            bg=DARK_PANEL,
            height=34
        )

        log.pack(
            side="bottom",
            fill="x",
            padx=23,
            pady=(0, 8)
        )

        log.pack_propagate(False)

        tk.Label(
            log,
            text="LIVE LOG",
            font=("Segoe UI", 9, "bold"),
            bg=DARK_PANEL,
            fg=YELLOW
        ).pack(
            side="left",
            padx=12
        )

        tk.Label(
            log,
            text=APP_VERSION,
            font=("Segoe UI", 9),
            bg=DARK_PANEL,
            fg=GRAY
        ).pack(
            side="right",
            padx=12
        )

        self.log_label = tk.Label(
            log,
            textvariable=self.log_message,
            font=("Segoe UI", 9),
            bg=DARK_PANEL,
            fg=WHITE
        )

        self.log_label.pack(side="left")


    def write_log(self, message):

        current_time = datetime.now().strftime(
            "%H:%M:%S"
        )

        self.log_message.set(
            f"[{current_time}] {message}"
        )


    # ======================================
    # 32. UPCOMING FEATURE HANDLER
    # ======================================

    def feature_placeholder(self, feature):

        self.write_log(
            feature + " selected."
        )

        messagebox.showinfo(
            "PARKSIM - Development Mode",
            feature + "\n\n"
            "This feature will be connected "
            "in upcoming versions."
        )


# ==========================================
# 33. APPLICATION LAUNCH FUNCTION
# ==========================================

def run_gui():

    root = tk.Tk()

    ParkingApp(root)

    root.mainloop()


# ==========================================
# 34. DIRECT GUI TESTING
# ==========================================

if __name__ == "__main__":

    run_gui()
