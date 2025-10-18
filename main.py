"""
main.py
Entry point for Truck Billing Management System (TBMS)

Initializes the application database and launches the Tkinter GUI.
"""

import os
import sys
import tkinter as tk
from tkinter import messagebox
import database
import start_ui

def check_environment():
    """Verify required components and files exist before starting."""
    # Check Python version
    if sys.version_info < (3, 12):
        messagebox.showerror(
            "Python Version Error",
            "Python 3.12 or higher is required to run this application."
        )
        sys.exit(1)

    # Check and initialize database
    try:
        database.init_db()
    except Exception as e:
        messagebox.showerror("Database Error", f"Failed to initialize database:\n{e}")
        sys.exit(1)

    # Check for logo (not mandatory)
    if not os.path.exists("logo.png"):
        messagebox.showwarning(
            "Logo Missing",
            "logo.png not found in the application directory.\nExcel reports will be generated without the logo."
        )


def main():
    """Main application startup."""
    check_environment()

    root = tk.Tk()
    start_ui.StartUI(root)  # Launch the dashboard
    root.mainloop()


if __name__ == "__main__":
    main()
