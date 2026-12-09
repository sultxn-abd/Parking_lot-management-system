
# ==========================================
# PARKSIM - PARKING LOT MANAGEMENT SYSTEM
# MODULE: GRAPHICAL USER INTERFACE
# VERSION: S1.1
# ==========================================

import tkinter as tk
from tkinter import messagebox


# ==========================================
# 1. APPLICATION CONFIGURATION
# ==========================================

APP_VERSION = "S1.1"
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

        # Main application window ki settings

        self.root.title(
            "PARKSIM | Parking Lot Management System"
        )

        self.root.geometry("1200x720")
        self.root.minsize(960, 600)
        self.root.configure(bg=BACKGROUND)

        # Initial parking information
        # Backend integration baad mein hogi

        self.capacity = PARKING_CAPACITY
        self.parked_count = 0
        self.waiting_count = 0

        # Vehicle input aur status variables

        self.vehicle_number = tk.StringVar()

        self.log_message = tk.StringVar(
            value="PARKSIM initialized. Facility ready."
        )

        # Application ke main sections

        self.create_header()
        self.create_statistics()
        self.create_activity_log()
        self.create_workspace()
        self.create_operator_panel()
        self.create_parking_canvas()


    # ======================================
    # 3. APPLICATION HEADER
    # ======================================

    def create_header(self):

        header = tk.Frame(
            self.root,
            bg=DARK_PANEL,
            height=75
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

        tk.Label(
            header,
            text="●  SYSTEM READY",
            font=("Segoe UI", 11, "bold"),
            bg=DARK_PANEL,
            fg=GREEN
        ).pack(
            side="right",
            padx=25
        )


    # ======================================
    # 4. PARKING STATISTICS
    # ======================================

    def create_statistics(self):

        statistics = tk.Frame(
            self.root,
            bg=BACKGROUND
        )

        statistics.pack(
            fill="x",
            padx=18,
            pady=15
        )

        self.stat_labels = {}

        cards = [
            ("CAPACITY", self.capacity, WHITE),
            ("PARKED", self.parked_count, GREEN),
            ("AVAILABLE", self.capacity, GREEN),
            ("WAITING", self.waiting_count, YELLOW)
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
                height=90,
                highlightbackground="#485158",
                highlightthickness=1
            )

            card.grid(
                row=0,
                column=index,
                sticky="nsew",
                padx=5
            )

            card.grid_propagate(False)

            tk.Label(
                card,
                text=title,
                font=("Segoe UI", 10, "bold"),
                bg=PANEL_COLOR,
                fg=GRAY
            ).pack(
                anchor="w",
                padx=15,
                pady=(8, 0)
            )

            value_label = tk.Label(
                card,
                text=f"{value:02d}",
                font=("Segoe UI", 28, "bold"),
                bg=PANEL_COLOR,
                fg=color
            )

            value_label.pack(
                anchor="w",
                padx=15
            )

            self.stat_labels[title] = value_label


    # ======================================
    # 5. MAIN WORKSPACE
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
            pady=(0, 12)
        )


    # ======================================
    # 6. OPERATOR CONTROL PANEL
    # ======================================

    def create_operator_panel(self):

        panel = tk.Frame(
            self.workspace,
            bg=DARK_PANEL,
            width=250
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
            font=("Segoe UI", 14, "bold"),
            bg=DARK_PANEL,
            fg=YELLOW
        ).pack(
            anchor="w",
            padx=15,
            pady=(18, 15)
        )

        tk.Label(
            panel,
            text="VEHICLE NUMBER",
            font=("Segoe UI", 10),
            bg=DARK_PANEL,
            fg=GRAY
        ).pack(
            anchor="w",
            padx=15
        )

        # Vehicle registration number input

        entry = tk.Entry(
            panel,
            textvariable=self.vehicle_number,
            font=("Segoe UI", 15, "bold"),
            bg=PANEL_COLOR,
            fg=WHITE,
            insertbackground=WHITE,
            relief="flat",
            justify="center"
        )

        entry.pack(
            fill="x",
            ipady=9,
            padx=15,
            pady=(7, 15)
        )

        # Operator buttons

        buttons = [
            ("+ PARK VEHICLE", YELLOW, DARK_PANEL),
            ("- REMOVE VEHICLE", "#934C39", WHITE),
            ("FIND VEHICLE", PANEL_COLOR, WHITE),
            ("PARKING HISTORY", PANEL_COLOR, WHITE),
            ("ALGORITHM MODE", PANEL_COLOR, WHITE)
        ]

        for title, background, foreground in buttons:

            button = tk.Button(
                panel,
                text=title,
                font=("Segoe UI", 10, "bold"),
                bg=background,
                fg=foreground,
                activebackground="#D4A90D",
                activeforeground=DARK_PANEL,
                relief="flat",
                borderwidth=0,
                cursor="hand2",
                pady=9,
                command=lambda name=title:
                    self.feature_placeholder(name)
            )

            button.pack(
                fill="x",
                padx=15,
                pady=4
            )

        tk.Label(
            panel,
            text="Development Version " + APP_VERSION,
            font=("Segoe UI", 9),
            bg=DARK_PANEL,
            fg=GRAY
        ).pack(
            side="bottom",
            pady=12
        )


    # ======================================
    # 7. PARKING CANVAS
    # ======================================

    def create_parking_canvas(self):

        # Canvas hamara graphical parking area hai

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

        # Window resize hone par map redraw hoga

        self.canvas.bind(
            "<Configure>",
            self.draw_parking_map
        )


    # ======================================
    # 8. PARKING MAP DRAW KARNA
    # ======================================

    def draw_parking_map(self, event=None):

        self.canvas.delete("all")

        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()

        if width < 100 or height < 100:
            return

        # Responsive coordinate system
        # Window size ke according map adjust hoga

        self.scale_x = width / 800
        self.scale_y = height / 440

        self.draw_main_parking()
        self.draw_road()
        self.draw_temporary_parking()
        self.draw_exit_gate()
        self.draw_waiting_lane()


    # ======================================
    # 9. DRAWING HELPER FUNCTIONS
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
             color=WHITE, size=11, bold=False,
             anchor="center"):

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
    # 10. MAIN PARKING STACK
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

        # Total 5 parking slots create karna

        slot_width = 144

        for index in range(self.capacity):

            x = 30 + index * 150

            self.rectangle(
                x, 49,
                x + slot_width, 150,
                fill=SLOT_COLOR,
                outline=WHITE,
                dash=(5, 4)
            )

            self.text(
                x + slot_width / 2,
                65,
                f"P{index + 1:02d}",
                GRAY,
                10
            )

            self.text(
                x + slot_width / 2,
                102,
                "FREE",
                GREEN,
                14,
                True
            )

            self.text(
                x + slot_width / 2,
                135,
                "Available",
                GRAY,
                9
            )

        self.text(
            20, 174,
            "STACK BOTTOM",
            GRAY, 9, False, "w"
        )

        self.text(
            780, 174,
            "GATE SIDE",
            YELLOW, 9, True, "e"
        )


    # ======================================
    # 11. ROAD MARKINGS
    # ======================================

    def draw_road(self):

        # Road ki dashed center line

        self.line(
            20, 197, 780, 197,
            fill=WHITE,
            width=2,
            dash=(18, 12)
        )

        # Vehicle movement direction

        self.line(
            340, 213, 460, 213,
            fill=YELLOW,
            width=2,
            arrow=tk.LAST
        )


    # ======================================
    # 12. TEMPORARY RELOCATION STACK
    # ======================================

    def draw_temporary_parking(self):

        self.text(
            20, 240,
            "ZONE B - TEMPORARY RELOCATION",
            YELLOW, 12, True, "w"
        )

        # Blocking vehicles temporarily yahan ayengi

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
    # 13. ENTRY AND EXIT GATE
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

        # Gate barrier draw karna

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

        # Barrier par red stripes

        for index in range(5):

            x = 630 + index * 26

            self.line(
                x, 295, x + 12, 295,
                fill=RED,
                width=6
            )

        self.text(
            690, 313,
            "GATE READY",
            GREEN, 9
        )


    # ======================================
    # 14. WAITING QUEUE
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

        self.text(
            400, 395,
            "No vehicles waiting",
            GRAY, 12
        )


    # ======================================
    # 15. LIVE ACTIVITY LOG
    # ======================================

    def create_activity_log(self):

        log = tk.Frame(
            self.root,
            bg=DARK_PANEL,
            height=42
        )

        log.pack(
            side="bottom",
            fill="x",
            padx=23,
            pady=(0, 12)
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
            textvariable=self.log_message,
            font=("Segoe UI", 10),
            bg=DARK_PANEL,
            fg=WHITE
        ).pack(side="left")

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


    # ======================================
    # 16. TEMPORARY FEATURE HANDLER
    # ======================================

    def feature_placeholder(self, feature):

        # Actual functionality future versions mein ayegi

        self.log_message.set(
            feature + " selected. Feature under development."
        )

        messagebox.showinfo(
            "PARKSIM - Development Mode",
            feature + "\n\n"
            "This feature will be connected "
            "in an upcoming version."
        )


# ==========================================
# 17. APPLICATION LAUNCH FUNCTION
# ==========================================

def run_gui():

    root = tk.Tk()

    ParkingApp(root)

    root.mainloop()


# ==========================================
# 18. DIRECT GUI TESTING
# ==========================================

if __name__ == "__main__":

    run_gui()
