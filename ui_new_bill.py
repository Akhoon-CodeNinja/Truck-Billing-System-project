# ui_new_bill.py
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import ui_main


def open_new_bill(parent):
    """
    Opens a window to collect Month, Year, Truck Number, and Rate,
    then launches the main TBMSApp UI.
    `parent` is the root window (dashboard) from which this function is called.
    """
    parent.withdraw()  # Hide dashboard while new bill window is open

    month_window = tk.Toplevel(parent)
    month_window.title("New Bill Details")
    month_window.geometry("350x340")
    month_window.resizable(False, False)
    month_window.configure(bg="#FFFFFF")

    # --- Month ---
    tk.Label(month_window, text="Select Month:", font=("Arial", 10, "bold"), bg="#FFFFFF").pack(pady=5)
    month_var = tk.StringVar()
    months = ["January", "February", "March", "April", "May", "June",
              "July", "August", "September", "October", "November", "December"]
    month_combo = ttk.Combobox(month_window, textvariable=month_var, values=months, state="readonly", font=("Arial", 10))
    month_combo.pack(pady=5)
    month_combo.current(datetime.now().month - 1)  # Set to current month

    # --- Year ---
    tk.Label(month_window, text="Enter Year:", font=("Arial", 10, "bold"), bg="#FFFFFF").pack(pady=5)
    year_var = tk.StringVar(value=str(datetime.now().year))
    ttk.Entry(month_window, textvariable=year_var, font=("Arial", 10)).pack(pady=5)

    # --- Truck Number ---
    tk.Label(month_window, text="Enter Truck Number:", font=("Arial", 10, "bold"), bg="#FFFFFF").pack(pady=5)
    truck_var = tk.StringVar()
    ttk.Entry(month_window, textvariable=truck_var, font=("Arial", 10)).pack(pady=5)

    # --- Rate ---
    tk.Label(month_window, text="Enter Rate (Rs per ton):", font=("Arial", 10, "bold"), bg="#FFFFFF").pack(pady=5)
    rate_var = tk.StringVar()
    rate_entry = ttk.Entry(month_window, textvariable=rate_var, font=("Arial", 10))
    rate_entry.pack(pady=5)


    # --- Continue Button ---
    def proceed():
        month = month_var.get()
        year = year_var.get()
        truck = truck_var.get().strip()
        rate = rate_var.get().strip()

        if not month or not year or not truck or not rate:
            messagebox.showwarning("Warning", "Please fill all fields.")
            return

        try:
            rate_value = float(rate)
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid numeric rate.")
            return

        # ✅ Convert month name to number (1-12)
        month_number = months.index(month) + 1

        month_window.destroy()
        parent.destroy()  # Close dashboard

        # Launch TBMSApp with numeric month
        root_main = tk.Tk()
        ui_main.TBMSApp(
            root_main,
            selected_month=month_number,  # ✅ Pass numeric month
            selected_year=year,
            truck_number=truck,
            rate=rate_value
        )
        root_main.mainloop()


    def go_back():
        month_window.destroy()
        parent.deiconify()

    ttk.Button(month_window, text="Continue", command=proceed).pack(pady=10)
    ttk.Button(month_window, text="Back", command=go_back).pack(pady=5)