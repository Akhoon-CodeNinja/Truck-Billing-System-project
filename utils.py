"""
utils.py
Utility & validation module for TBMS
"""
import re
from datetime import datetime
from tkinter import messagebox

def is_valid_date(date_str: str) -> bool:
    try:
        dt = datetime.strptime(date_str, "%d/%m/%Y")
        if dt.date() > datetime.today().date():
            return False
        return True
    except ValueError:
        return False

def to_iso_date(date_str: str) -> str:
    return datetime.strptime(date_str, "%d/%m/%Y").strftime("%Y-%m-%d")

def round2(value):
    try:
        return round(float(value), 2)
    except Exception:
        return 0.00

def validate_date(value: str):
    if not value or not is_valid_date(value):
        return False, "Invalid date format. Use DD/MM/YYYY"
    return True, ""

def validate_truck(value: str):
    if not value or len(value) < 3 or len(value) > 20 or not re.match(r"^[A-Za-z0-9\-]+$", value):
        return False, "Truck number required (3-20 characters)"
    return True, ""

def validate_location(value: str):
    if not value or len(value) < 2 or len(value) > 50:
        return False, "Location required (2-50 characters)"
    return True, ""

def validate_dc(value: str):
    if not value or len(value) < 1 or len(value) > 20:
        return False, "D.C# required"
    return True, ""

def validate_item(value: str):
    if not value or len(value) < 2 or len(value) > 100:
        return False, "Item description required (2-100 characters)"
    return True, ""

def validate_quantity(value: str):
    try:
        q = int(value)
        if q < 1 or q > 10000:
            return False, "Quantity must be positive number (1-10000)"
        return True, ""
    except ValueError:
        return False, "Quantity must be a valid number"

def validate_weight(value: str):
    try:
        w = float(value)
        if w <= 0.0:
            return False, "Weight must be positive decimal number"
        if not re.match(r"^\d+(\.\d{1,2})?$", value):
            return False, "Weight can have at most 2 decimal places"
        return True, ""
    except ValueError:
        return False, "Weight must be a valid decimal number"

def validate_rate(value: str):
    if value.strip() == "":
        return False, "Rate cannot be empty"
    
    # ✅ First check format: digits + optional . + up to 2 digits
    if not re.match(r'^\d+(\.\d{1,3})?$', value):
        return False, "Rate can have at most 2 decimal places (e.g., 10 or 10.25)"
    
    try:
        r = float(value)
        if r <= 0:
            return False, "Rate must be positive (e.g., 0.01 or greater)"
        return True, ""
    except ValueError:
        return False, "Rate must be a valid number"

def validate_all_fields(data: dict):
    validators = {
        "date": validate_date,
        "truck_no": validate_truck,
        "location": validate_location,
        "dc_no": validate_dc,
        "item": validate_item,
        "quantity": validate_quantity,
        "weight": validate_weight,
        "rate": validate_rate,
    }
    for field, func in validators.items():
        ok, msg = func(data.get(field, "").strip())
        if not ok:
            return False, f"{msg}"
    return True, ""

def is_duplicate_entry(existing_rows: list, new_entry: dict) -> bool:
    for row in existing_rows:
        if (
            row.get("truck_no") == new_entry.get("truck_no")
            and row.get("dc_no") == new_entry.get("dc_no")
            and row.get("date") == new_entry.get("date")
        ):
            return True
    return False

def show_error(msg: str):
    messagebox.showerror("Error", msg)

def show_info(msg: str):
    messagebox.showinfo("Information", msg)

def show_warning(msg: str):
    messagebox.showwarning("Warning", msg)

def ask_confirm(msg: str) -> bool:
    return messagebox.askyesno("Confirmation", msg)

def currency_format(value: float) -> str:
    try:
        return f"Rs. {float(value):,.2f}"
    except Exception:
        return "Rs. 0.00"

def clear_entry_fields(entries: dict):
    for e in entries.values():
        try:
            e.delete(0, "end")
        except Exception:
            pass
