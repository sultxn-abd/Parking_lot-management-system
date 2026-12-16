
# ==========================================
# PARKSIM - PARKING LOT MANAGEMENT SYSTEM
# MODULE: VEHICLE GRAPHICS
# VERSION: S1.3
# ==========================================

import tkinter as tk


# ==========================================
# 1. VEHICLE COLOR PALETTE
# ==========================================

VEHICLE_COLORS = [
    "#C5CBD0",  # Silver
    "#B94C42",  # Red
    "#407AB5",  # Blue
    "#D1A44C",  # Golden
    "#668B70",  # Green
    "#E5E7EB",  # White
    "#52525B",  # Dark gray
    "#8B6AAE",  # Purple
    "#C47B45",  # Orange
    "#497F83"   # Teal
]


# ==========================================
# 2. AUTOMATIC VEHICLE COLOR
# ==========================================

def get_vehicle_color(vehicle_number):

    # Number plate se consistent color select karna

    total = 0

    for character in vehicle_number:

        total += ord(character)

    index = total % len(VEHICLE_COLORS)

    return VEHICLE_COLORS[index]


# ==========================================
# 3. VEHICLE DRAWING FUNCTION
# ==========================================

def draw_vehicle(canvas, x, y, width, height,
                 vehicle_number, color=None,
                 tag="vehicle"):

    # Vehicle ka default color select karna

    if color is None:

        color = get_vehicle_color(vehicle_number)

    # Relative coordinates use karenge
    # Taake car kisi bhi size mein draw ho sake

    def rectangle(x1, y1, x2, y2, **options):

        return canvas.create_rectangle(
            x + x1 * width,
            y + y1 * height,
            x + x2 * width,
            y + y2 * height,
            tags=(tag,),
            **options
        )


    def oval(x1, y1, x2, y2, **options):

        return canvas.create_oval(
            x + x1 * width,
            y + y1 * height,
            x + x2 * width,
            y + y2 * height,
            tags=(tag,),
            **options
        )


    def polygon(points, **options):

        coordinates = []

        for px, py in points:

            coordinates.append(x + px * width)
            coordinates.append(y + py * height)

        return canvas.create_polygon(
            *coordinates,
            tags=(tag,),
            **options
        )


    # ======================================
    # 4. VEHICLE SHADOW
    # ======================================

    rectangle(
        0.03, 0.10,
        1.03, 1.10,
        fill="#22282C",
        outline=""
    )


    # ======================================
    # 5. VEHICLE TIRES
    # ======================================

    tire_positions = [
        (0.15, -0.08),
        (0.72, -0.08),
        (0.15, 0.88),
        (0.72, 0.88)
    ]

    for tx, ty in tire_positions:

        rectangle(
            tx, ty,
            tx + 0.15,
            ty + 0.20,
            fill="#111416",
            outline="#090B0C"
        )


    # ======================================
    # 6. MAIN VEHICLE BODY
    # ======================================

    polygon(
        [
            (0.03, 0.15),
            (0.12, 0.03),
            (0.85, 0.03),
            (0.97, 0.17),
            (1.00, 0.35),
            (1.00, 0.65),
            (0.97, 0.83),
            (0.85, 0.97),
            (0.12, 0.97),
            (0.03, 0.85),
            (0.00, 0.65),
            (0.00, 0.35)
        ],
        fill=color,
        outline="#171A1D",
        width=2,
        smooth=True,
        splinesteps=12
    )


    # ======================================
    # 7. FRONT WINDSHIELD
    # ======================================

    polygon(
        [
            (0.57, 0.23),
            (0.73, 0.12),
            (0.79, 0.24),
            (0.79, 0.76),
            (0.73, 0.88),
            (0.57, 0.77)
        ],
        fill="#233746",
        outline="#17242D"
    )


    # ======================================
    # 8. REAR WINDSHIELD
    # ======================================

    polygon(
        [
            (0.18, 0.20),
            (0.31, 0.27),
            (0.31, 0.73),
            (0.18, 0.80),
            (0.14, 0.65),
            (0.14, 0.35)
        ],
        fill="#233746",
        outline="#17242D"
    )


    # ======================================
    # 9. VEHICLE ROOF AND SIDE WINDOWS
    # ======================================

    rectangle(
        0.32, 0.10,
        0.57, 0.22,
        fill="#233746",
        outline=""
    )

    rectangle(
        0.32, 0.78,
        0.57, 0.90,
        fill="#233746",
        outline=""
    )

    rectangle(
        0.33, 0.25,
        0.56, 0.75,
        fill=color,
        outline="#A1A1AA"
    )


    # ======================================
    # 10. SIDE MIRRORS
    # ======================================

    oval(
        0.62, -0.10,
        0.72, 0.07,
        fill=color,
        outline="#171A1D"
    )

    oval(
        0.62, 0.93,
        0.72, 1.10,
        fill=color,
        outline="#171A1D"
    )


    # ======================================
    # 11. FRONT HEADLIGHTS
    # ======================================

    rectangle(
        0.91, 0.12,
        0.97, 0.30,
        fill="#FFF4C2",
        outline=""
    )

    rectangle(
        0.91, 0.70,
        0.97, 0.88,
        fill="#FFF4C2",
        outline=""
    )


    # ======================================
    # 12. REAR TAILLIGHTS
    # ======================================

    rectangle(
        0.03, 0.13,
        0.08, 0.30,
        fill="#EF4444",
        outline=""
    )

    rectangle(
        0.03, 0.70,
        0.08, 0.87,
        fill="#EF4444",
        outline=""
    )


    # ======================================
    # 13. FRONT GRILLE
    # ======================================

    rectangle(
        0.95, 0.37,
        0.99, 0.63,
        fill="#252A2E",
        outline=""
    )


    # ======================================
    # 14. NUMBER PLATE
    # ======================================

    plate_y = y + height * 1.28

    plate_width = width * 0.82

    plate_height = max(13, height * 0.28)

    center_x = x + width / 2

    canvas.create_rectangle(
        center_x - plate_width / 2,
        plate_y - plate_height / 2,
        center_x + plate_width / 2,
        plate_y + plate_height / 2,
        fill="#E5E7EB",
        outline="#9CA3AF",
        tags=(tag,)
    )

    canvas.create_text(
        center_x,
        plate_y,
        text=vehicle_number,
        font=(
            "Segoe UI",
            max(7, int(height * 0.20)),
            "bold"
        ),
        fill="#171717",
        tags=(tag,)
    )

    return tag


# ==========================================
# 15. INDEPENDENT GRAPHICS TEST
# ==========================================

if __name__ == "__main__":

    root = tk.Tk()

    root.title("PARKSIM - Vehicle Graphics Test")

    root.geometry("850x300")

    canvas = tk.Canvas(
        root,
        bg="#41494E",
        highlightthickness=0
    )

    canvas.pack(fill="both", expand=True)

    canvas.create_text(
        425, 30,
        text="PARKSIM VEHICLE GRAPHICS TEST",
        font=("Segoe UI", 18, "bold"),
        fill="#FACC15"
    )

    for index in range(5):

        draw_vehicle(
            canvas,
            x=35 + index * 165,
            y=100,
            width=120,
            height=55,
            vehicle_number=f"KHI-{101 + index}",
            color=VEHICLE_COLORS[index],
            tag=f"test_car_{index}"
        )

    root.mainloop()
