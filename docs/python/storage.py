import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile


# Pehle temporary file mein save, phir original ko replace karo
def save_data(filename, data):
    path = Path(filename)
    temp_path = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent,
            prefix=path.name + ".", suffix=".tmp", delete=False
        ) as file:
            temp_path = Path(file.name)
            json.dump(data, file, indent=4, allow_nan=False)
        os.replace(temp_path, path)
    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()


# Missing file = new session. Invalid JSON = error, not silent overwrite.
def load_data(filename):
    try:
        with open(filename, "r", encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError:
        return {}
    except (json.JSONDecodeError, UnicodeError) as error:
        raise ValueError("Parking data file is invalid; original file preserved.") from error

    if not isinstance(data, dict):
        raise ValueError("Parking data must be a JSON object.")
    return data
