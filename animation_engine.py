
# ==========================================
# PARKSIM - PARKING LOT MANAGEMENT SYSTEM
# MODULE: ANIMATION ENGINE
# VERSION: S1.6
# ==========================================

from vehicle_graphics import draw_vehicle


# ==========================================
# 1. ANIMATION ENGINE CLASS
# ==========================================

class AnimationEngine:

    def __init__(self, app):

        self.app = app

        self.frame_delay = 20
        self.duration = 500

        self.moving_vehicle = None

        self.gate_progress = 0.0


    # ======================================
    # 2. ANIMATION SPEED
    # ======================================

    def set_speed(self, speed):

        speeds = {
            "Slow": 1000,
            "Normal": 500,
            "Fast": 220
        }

        self.duration = speeds.get(speed, 500)


    # ======================================
    # 3. SLOT COORDINATES
    # ======================================

    def slot_position(self, zone, index):

        positions = {
            "main": 33,
            "temporary": 204,
            "waiting": 346
        }

        x = 47 + index * 150
        y = positions[zone] + 25

        return x, y


    # ======================================
    # 4. SMOOTH MOVEMENT CALCULATION
    # ======================================

    def smooth_progress(self, progress):

        # Smooth acceleration aur deceleration

        return progress * progress * (
            3 - 2 * progress
        )


    # ======================================
    # 5. VEHICLE MOVEMENT
    # ======================================

    def move_vehicle(
        self, vehicle, start, end, callback
    ):

        frames = max(
            1,
            self.duration // self.frame_delay
        )

        def animate(frame):

            progress = frame / frames

            progress = self.smooth_progress(
                progress
            )

            x = start[0] + (
                end[0] - start[0]
            ) * progress

            y = start[1] + (
                end[1] - start[1]
            ) * progress

            self.moving_vehicle = (
                vehicle, x, y
            )

            self.app.draw_parking_map()

            if frame < frames:

                self.app.root.after(
                    self.frame_delay,
                    lambda: animate(frame + 1)
                )

            else:

                self.moving_vehicle = None

                callback()

        animate(0)


    # ======================================
    # 6. DRAW MOVING VEHICLE
    # ======================================

    def draw_moving_vehicle(self):

        if self.moving_vehicle is None:

            return

        vehicle, x, y = self.moving_vehicle

        draw_vehicle(
            canvas=self.app.canvas,
            x=x * self.app.scale_x,
            y=y * self.app.scale_y,
            width=106 * self.app.scale_x,
            height=35 * self.app.scale_y,
            vehicle_number=vehicle,
            tag="moving_vehicle"
        )


    # ======================================
    # 7. GATE BARRIER ANIMATION
    # ======================================

    def animate_gate(self, opening, callback):

        start = self.gate_progress

        target = 1.0 if opening else 0.0

        frames = max(
            1,
            self.duration // (
                self.frame_delay * 2
            )
        )

        def animate(frame):

            progress = frame / frames

            self.gate_progress = start + (
                target - start
            ) * progress

            self.app.draw_parking_map()

            if frame < frames:

                self.app.root.after(
                    self.frame_delay,
                    lambda: animate(frame + 1)
                )

            else:

                self.gate_progress = target

                callback()

        animate(0)
