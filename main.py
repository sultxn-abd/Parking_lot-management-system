
# ==========================================
# PARKSIM - PARKING LOT MANAGEMENT SYSTEM
# MODULE: MAIN APPLICATION
# VERSION: S1.2
# ==========================================

from gui import (
    run_gui,
    APP_VERSION,
    PARKING_CAPACITY
)


# ==========================================
# 1. APPLICATION CONFIGURATION
# ==========================================

APP_NAME = "PARKSIM"

PROJECT_NAME = "Parking Lot Management System"


# ==========================================
# 2. WELCOME SCREEN
# ==========================================

def show_welcome():

    print("=" * 55)

    print(APP_NAME.center(55))
    print(PROJECT_NAME.center(55))

    print("=" * 55)

    print("Version:", APP_VERSION)
    print("Parking Capacity:", PARKING_CAPACITY)

    print("\nData Structures Lab Project")
    print("Sindh Madressatul Islam University")
    print("Department of Artificial Intelligence")

    print("\nDeveloped By:")
    print("Sultan Abdullah")
    print("Zainab Asif Awan")
    print("Samra")

    print("=" * 55)


# ==========================================
# 3. MAIN APPLICATION FUNCTION
# ==========================================

def main():

    # Project information terminal mein show karna

    show_welcome()

    print("\nInitializing PARKSIM environment...")

    # Graphical interface launch karna

    run_gui()

    print("\nPARKSIM closed successfully.")


# ==========================================
# 4. PROGRAM ENTRY POINT
# ==========================================

if __name__ == "__main__":

    main()
