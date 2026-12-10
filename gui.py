
# ==========================================
# PARKSIM - PARKING LOT MANAGEMENT SYSTEM
# MODULE: GRAPHICAL USER INTERFACE
# VERSION: S1.3
# ==========================================

import tkinter as tk

from tkinter import messagebox
from datetime import datetime
from vehicle_graphics import draw_vehicle


# ==========================================
# 1. APPLICATION CONFIGURATION
# ==========================================

APP_VERSION = "S1.3"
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

        self.root.geometry("1200x740")
        self.root.minsize(960, 650)
        self.root.configure(bg=BACKGROUND)

        self.capacity = PARKING_CAPACITY

        # Temporary vehicle records
        # Actual Stack aur Queue integration baad mein hogi

        self.parked_vehicles = []
        self.waiting_vehicles = []

        self.next_vehicle_id = 101

        self.vehicle_number = tk.StringVar()

        self.log_message = tk.StringVar(
            value="PARKSIM initialized. Simulation ready."
        )

        self.stat_labels = {}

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


    # ======================================
    # 4. APPLICATION HEADER
    # ======================================

    def create_header(self):

        header = tk.Frame(
            self.root,
            bg=DARK_PANEL,
            height=70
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
    # 5. PARKING STATISTICS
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
            ("WAITING", 0, YELLOW)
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
                height=72,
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
                font=("Segoe UI", 10, "bold"),
                bg=PANEL_COLOR,
                fg=GRAY
            ).pack(
                anchor="w",
                padx=15,
                pady=(4, 0)
            )

            value_label = tk.Label(
                card,
                text=f"{value:02d}",
                font=("Segoe UI", 25, "bold"),
                bg=PANEL_COLOR,
                fg=color
            )

            value_label.pack(
                anchor="w",
                padx=15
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
            text="PARKING OCCUPANCY",
            font=("Segoe UI", 10, "bold"),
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
            height=12,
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
    # 7. OCCUPANCY CALCULATION
    # ======================================

    def get_occupancy(self):

        if self.capacity == 0:

            return 0

        return (
            self.parked_count / self.capacity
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

        available = self.capacity - self.parked_count

        self.stat_labels["CAPACITY"].configure(
            text=f"{self.capacity:02d}"
        )

        self.stat_labels["PARKED"].configure(
            text=f"{self.parked_count:02d}"
        )

        self.stat_labels["AVAILABLE"].configure(
            text=f"{available:02d}",
            fg=RED if available == 0 else GREEN
        )

        self.stat_labels["WAITING"].configure(
            text=f"{self.waiting_count:02d}"
        )

        self.occupancy_label.configure(
            text=f"{self.get_occupancy():.0f}%",
            fg=self.get_occupancy_color()
        )

        if available == 0:

            self.facility_status.configure(
                text="PARKING FULL",
                fg=RED
            )

        else:

            self.facility_status.configure(
                text="SPACES AVAILABLE",
                fg=GREEN
            )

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
            font=("Segoe UI", 13, "bold"),
            bg=DARK_PANEL,
            fg=YELLOW
        ).pack(
            anchor="w",
            padx=12,
            pady=(10, 6)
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

        tk.Entry(
            panel,
            textvariable=self.vehicle_number,
            font=("Segoe UI", 14, "bold"),
            bg=PANEL_COLOR,
            fg=WHITE,
            insertbackground=WHITE,
            relief="flat",
            justify="center"
        ).pack(
            fill="x",
            ipady=4,
            padx=12,
            pady=(4, 6)
        )

        buttons = [
            ("+ PARK VEHICLE", YELLOW, DARK_PANEL),
            ("- REMOVE VEHICLE", "#934C39", WHITE),
            ("FIND VEHICLE", PANEL_COLOR, WHITE),
            ("PARKING HISTORY", PANEL_COLOR, WHITE),
            ("ALGORITHM MODE", PANEL_COLOR, WHITE)
        ]

        for title, background, foreground in buttons:

            tk.Button(
                panel,
                text=title,
                font=("Segoe UI", 9, "bold"),
                bg=background,
                fg=foreground,
                relief="flat",
                cursor="hand2",
                pady=3,
                command=lambda name=title:
                    self.feature_placeholder(name)
            ).pack(
                fill="x",
                padx=12,
                pady=2
            )

        tk.Frame(
            panel,
            bg="#485158",
            height=1
        ).pack(
            fill="x",
            padx=12,
            pady=6
        )

        tk.Label(
            panel,
            text="SIMULATION MODE",
            font=("Segoe UI", 9, "bold"),
            bg=DARK_PANEL,
            fg=ORANGE
        ).pack()

        simulation_buttons = [
            ("Simulate Arrival", self.simulate_arrival),
            ("Simulate Departure", self.simulate_departure),
            ("Load Demo Vehicles", self.load_demo),
            ("Reset Simulation", self.reset_simulation)
        ]

        for title, function in simulation_buttons:

            tk.Button(
                panel,
                text=title,
                font=("Segoe UI", 9),
                bg=PANEL_COLOR,
                fg=WHITE,
                relief="flat",
                cursor="hand2",
                command=function
            ).pack(
                fill="x",
                padx=12,
                pady=1
            )


    # ======================================
    # 11. SIMULATED VEHICLE ARRIVAL
    # ======================================

    def simulate_arrival(self):

        # Har simulated vehicle ka unique number

        vehicle = f"KHI-{self.next_vehicle_id}"

        self.next_vehicle_id += 1

        if self.parked_count < self.capacity:

            self.parked_vehicles.append(vehicle)

            self.write_log(
                f"SIMULATION: {vehicle} parked."
            )

        else:

            self.waiting_vehicles.append(vehicle)

            self.write_log(
                f"SIMULATION: {vehicle} joined waiting lane."
            )

        self.refresh_dashboard()


    # ======================================
    # 12. SIMULATED VEHICLE DEPARTURE
    # ======================================

    def simulate_departure(self):

        if self.parked_count == 0:

            self.write_log(
                "SIMULATION: No parked vehicles."
            )

            return

        # Temporary LIFO behavior for graphics testing

        departed = self.parked_vehicles.pop()

        if self.waiting_count > 0:

            admitted = self.waiting_vehicles.pop(0)

            self.parked_vehicles.append(admitted)

            self.write_log(
                f"{departed} departed. {admitted} admitted."
            )

        else:

            self.write_log(
                f"SIMULATION: {departed} departed."
            )

        self.refresh_dashboard()


    # ======================================
    # 13. DEMO VEHICLES
    # ======================================

    def load_demo(self):

        # Demo presentation ke liye sample vehicles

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

        self.next_vehicle_id = 108

        self.write_log(
            "SIMULATION: Demo vehicles loaded."
        )

        self.refresh_dashboard()


    def reset_simulation(self):

        self.parked_vehicles.clear()
        self.waiting_vehicles.clear()

        self.next_vehicle_id = 101

        self.vehicle_number.set("")

        self.write_log(
            "SIMULATION: Parking environment reset."
        )

        self.refresh_dashboard()


    # ======================================
    # 14. PARKING CANVAS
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
        self.scale_y = height / 440

        self.draw_main_parking()
        self.draw_road()
        self.draw_temporary_parking()
        self.draw_exit_gate()
        self.draw_waiting_lane()


    # ======================================
    # 15. DRAWING HELPERS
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


    def text(self, x, y, value,
             color=WHITE, size=11,
             bold=False, anchor="center"):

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
    # 16. GRAPHICAL MAIN PARKING STACK
    # ======================================

    def draw_main_parking(self):

        self.text(
            20, 20,
            "ZONE A - MAIN PARKING STACK (LIFO)",
            YELLOW, 13, True, "w"
        )

        self.rectangle(
            20, 40, 780, 160,
            fill=SLOT_COLOR,
            outline=YELLOW,
            width=2
        )

        slot_width = 144

        for index in range(self.capacity):

            x = 30 + index * 150

            occupied = index < self.parked_count

            is_top = (
                occupied and
                index == self.parked_count - 1
            )

            border = YELLOW if is_top else WHITE

            self.rectangle(
                x, 49,
                x + slot_width, 150,
                fill="#343B40" if occupied else SLOT_COLOR,
                outline=border,
                dash=(5, 4),
                width=2 if is_top else 1
            )

            self.text(
                x + slot_width / 2,
                62,
                f"P{index + 1:02d}",
                GRAY,
                10
            )

            if occupied:

                vehicle = self.parked_vehicles[index]

                # Graphics module se car draw karna

                draw_vehicle(
                    canvas=self.canvas,
                    x=(x + 17) * self.scale_x,
                    y=78 * self.scale_y,
                    width=110 * self.scale_x,
                    height=42 * self.scale_y,
                    vehicle_number=vehicle,
                    tag=f"parked_{index}"
                )

            else:

                self.text(
                    x + slot_width / 2,
                    100,
                    "FREE",
                    GREEN, 14, True
                )

                self.text(
                    x + slot_width / 2,
                    135,
                    "Available",
                    GRAY, 9
                )

        self.text(
            20, 174,
            "STACK BOTTOM",
            GRAY, 9, False, "w"
        )

        if self.parked_count > 0:

            self.text(
                400, 174,
                "STACK TOP: " + self.parked_vehicles[-1],
                YELLOW, 10, True
            )

        self.text(
            780, 174,
            "GATE SIDE",
            YELLOW, 9, True, "e"
        )


    # ======================================
    # 17. ROAD MARKINGS
    # ======================================

    def draw_road(self):

        self.line(
            20, 197, 780, 197,
            fill=WHITE,
            width=2,
            dash=(18, 12)
        )

        self.line(
            340, 213, 460, 213,
            fill=YELLOW,
            width=2,
            arrow=tk.LAST
        )


    # ======================================
    # 18. TEMPORARY RELOCATION ZONE
    # ======================================

    def draw_temporary_parking(self):

        self.text(
            20, 240,
            "ZONE B - TEMPORARY RELOCATION",
            YELLOW, 12, True, "w"
        )

        for index in range(self.capacity):

            x = 20 + index * 112

            self.rectangle(
                x, 260,
                x + 104, 325,
                fill=SLOT_COLOR,
                outline=YELLOW,
                dash=(5, 4)
            )

            self.text(
                x + 52, 280,
                f"TEMP {index + 1}",
                YELLOW, 10
            )

            self.text(
                x + 52, 305,
                "EMPTY",
                GRAY, 9
            )


    # ======================================
    # 19. ENTRY AND EXIT GATE
    # ======================================

    def draw_exit_gate(self):

        self.rectangle(
            600, 260, 780, 325,
            fill="#253E32",
            outline=GREEN,
            width=2
        )

        self.text(
            690, 276,
            "ENTRY / EXIT GATE",
            GREEN, 10, True
        )

        self.rectangle(
            615, 290, 626, 316,
            fill=YELLOW,
            outline=""
        )

        self.line(
            625, 295, 760, 295,
            fill=WHITE,
            width=6
        )

        for index in range(5):

            x = 630 + index * 26

            self.line(
                x, 295, x + 12, 295,
                fill=RED,
                width=6
            )

        full = self.parked_count == self.capacity

        self.text(
            690, 313,
            "ENTRY FULL" if full else "GATE READY",
            RED if full else GREEN,
            9
        )


    # ======================================
    # 20. WAITING QUEUE DISPLAY
    # ======================================

    def draw_waiting_lane(self):

        self.text(
            20, 350,
            "ZONE C - WAITING QUEUE (FIFO)",
            ORANGE, 12, True, "w"
        )

        self.rectangle(
            20, 370, 780, 420,
            fill=SLOT_COLOR,
            outline=ORANGE,
            dash=(6, 4)
        )

        if self.waiting_count == 0:

            self.text(
                400, 395,
                "No vehicles waiting",
                GRAY, 12
            )

        else:

            self.text(
                35, 385,
                f"WAITING: {self.waiting_count}",
                ORANGE, 10, True, "w"
            )

            self.text(
                35, 405,
                "NEXT: " + self.waiting_vehicles[0],
                WHITE, 10, False, "w"
            )

            # Abhi first three waiting records show honge

            for index, vehicle in enumerate(
                self.waiting_vehicles[:3]
            ):

                x = 300 + index * 145

                self.rectangle(
                    x, 379,
                    x + 130, 411,
                    fill="#5B4C36",
                    outline=ORANGE
                )

                self.text(
                    x + 65, 395,
                    vehicle,
                    WHITE, 10, True
                )


    # ======================================
    # 21. ACTIVITY LOG
    # ======================================

    def create_activity_log(self):

        log = tk.Frame(
            self.root,
            bg=DARK_PANEL,
            height=38
        )

        log.pack(
            side="bottom",
            fill="x",
            padx=23,
            pady=(0, 10)
        )

        log.pack_propagate(False)

        tk.Label(
            log,
            text="LIVE LOG",
            font=("Segoe UI", 10, "bold"),
            bg=DARK_PANEL,
            fg=YELLOW
        ).pack(
            side="left",
            padx=12
        )

        tk.Label(
            log,
            text=APP_VERSION,
            font=("Segoe UI", 10),
            bg=DARK_PANEL,
            fg=GRAY
        ).pack(
            side="right",
            padx=12
        )

        tk.Label(
            log,
            textvariable=self.log_message,
            font=("Segoe UI", 9),
            bg=DARK_PANEL,
            fg=WHITE
        ).pack(side="left")


    def write_log(self, message):

        current_time = datetime.now().strftime(
            "%H:%M:%S"
        )

        self.log_message.set(
            f"[{current_time}] {message}"
        )


    # ======================================
    # 22. TEMPORARY FEATURE HANDLER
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
# 23. APPLICATION LAUNCH FUNCTION
# ==========================================

def run_gui():

    root = tk.Tk()

    ParkingApp(root)

    root.mainloop()


# ==========================================
# 24. DIRECT GUI TESTING
# ==========================================

if __name__ == "__main__":

    run_gui()
