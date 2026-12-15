import json


# Data ko JSON file mein save karna
def save_data(filename, data):
    with open(filename, "w") as f:
        json.dump(data, f, indent=4)


# JSON file se data wapas load karna
def load_data(filename):
    try:
        with open(filename, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}