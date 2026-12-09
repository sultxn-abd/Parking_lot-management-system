
# ==========================================
# PARKING LOT MANAGEMENT SYSTEM
# MODULE: MAIN APPLICATION
# VERSION: S1.0
# ==========================================


# ==========================================
# 1. APPLICATION CONFIGURATION
# ==========================================

APP_NAME = "Parking Lot Management System"
APP_VERSION = "1.0"
PARKING_CAPACITY = 5


# ==========================================
# 2. WELCOME SCREEN
# ==========================================

def show_welcome():

    # Application ki basic information show karna

    print("=" * 50)
    print(APP_NAME.upper())
    print("=" * 50)

    print("Version:", APP_VERSION)
    print("Parking Capacity:", PARKING_CAPACITY)

    print("\nData Structures Lab Project")
    print("Sindh Madressatul Islam University")

    print("\nDeveloped By:")
    print("Sultan Abdullah")
    print("Zainab Asif Awan")
    print("Samra")

    print("=" * 50)


# ==========================================
# 3. MAIN APPLICATION FUNCTION
# ==========================================

def main():

    # Welcome screen display karna

    show_welcome()

    # Application startup message

    print("\nApplication initialized successfully.")
    print("Parking system is ready for further development.")


# ==========================================
# 4. PROGRAM ENTRY POINT
# ==========================================

# Program ki execution yahan se start hogi

if __name__ == "__main__":

    main()
