import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

CONFIG_FILE = "config.json"

# -------------------------------
# Default Settings
# -------------------------------
default_settings = {
    "company_name": "Dilawer Transport Co.",
    "db_path": "tbms.db",
    "theme": "Light",
    "username": "admin",
    "password": "1234"
}

# -------------------------------
# Helper functions for config
# -------------------------------
def load_settings():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    return default_settings.copy()

def save_settings(settings):
    with open(CONFIG_FILE, "w") as f:
        json.dump(settings, f, indent=4)


# -------------------------------
# Settings Window
# -------------------------------
class SettingsWindow:
    def __init__(self, parent):
        self.parent = parent
        self.settings = load_settings()

        self.win = tk.Toplevel(parent)
        self.win.title("TBMS - Settings")
        self.win.geometry("800x600")
        self.win.configure(bg="#FFFFFF")
        self.win.resizable(True, True)

        tk.Label(self.win, text="⚙️ Settings",
                 font=("Segoe UI", 16, "bold"),
                 bg="#FFFFFF", fg="black").pack(pady=15)

        # --- Company Name ---
        tk.Label(self.win, text="Company Name:", font=("Segoe UI", 11),
                 bg="#FFFFFF", fg="black").pack(anchor="w", padx=30, pady=(10, 2))
        self.company_name_var = tk.StringVar(value=self.settings.get("company_name"))
        ttk.Entry(self.win, textvariable=self.company_name_var, width=45).pack(padx=30, pady=5)

        # --- Database File ---
        tk.Label(self.win, text="Database File (Optional):", font=("Segoe UI", 11),
                 bg="#FFFFFF", fg="black").pack(anchor="w", padx=30, pady=(10, 2))
        self.db_path_var = tk.StringVar(value=self.settings.get("db_path"))
        ttk.Entry(self.win, textvariable=self.db_path_var, width=45).pack(padx=30, pady=5)

        # --- Theme ---
        tk.Label(self.win, text="Theme:", font=("Segoe UI", 11),
                 bg="#FFFFFF", fg="black").pack(anchor="w", padx=30, pady=(10, 2))
        self.theme_var = tk.StringVar(value=self.settings.get("theme"))
        self.theme_combo = ttk.Combobox(
            self.win, textvariable=self.theme_var,
            values=["Light", "Dark"], state="readonly", width=42
        )
        self.theme_combo.pack(padx=30, pady=5)
        self.theme_combo.current(0 if self.settings.get("theme")=="Light" else 1)

        # --- Security ---
        tk.Label(self.win, text="Admin Username:", font=("Segoe UI", 11),
                 bg="#FFFFFF", fg="black").pack(anchor="w", padx=30, pady=(10, 2))
        self.username_var = tk.StringVar(value=self.settings.get("username"))
        ttk.Entry(self.win, textvariable=self.username_var, width=45).pack(padx=30, pady=5)

        tk.Label(self.win, text="Admin Password:", font=("Segoe UI", 11),
                 bg="#FFFFFF", fg="black").pack(anchor="w", padx=30, pady=(10, 2))
        self.password_var = tk.StringVar(value=self.settings.get("password"))
        ttk.Entry(self.win, textvariable=self.password_var, width=45, show="*").pack(padx=30, pady=5)

        # --- Buttons ---
        btn_frame = tk.Frame(self.win, bg="#FFFFFF")
        btn_frame.pack(pady=20)
        ttk.Button(btn_frame, text="Apply Changes", command=self.apply_changes).grid(row=0, column=0, padx=10)
        ttk.Button(btn_frame, text="Save & Close", command=self.save_settings).grid(row=0, column=1, padx=10)

    # --- Apply changes without saving ---
    def apply_changes(self):
        company = self.company_name_var.get().strip()
        theme = self.theme_var.get()

        if theme == "Dark":
            self.parent.configure(bg="#2C3E50")
        else:
            self.parent.configure(bg="#F9F9F9")

        messagebox.showinfo(
            "Changes Applied",
            f"✅ Company: {company}\n🎨 Theme: {theme}\n(Changes applied temporarily)"
        )

    # --- Save settings permanently ---
    def save_settings(self):
        self.settings["company_name"] = self.company_name_var.get().strip()
        self.settings["db_path"] = self.db_path_var.get().strip()
        self.settings["theme"] = self.theme_var.get()
        self.settings["username"] = self.username_var.get().strip()
        self.settings["password"] = self.password_var.get().strip()

        save_settings(self.settings)

        if self.settings["theme"] == "Dark":
            self.parent.configure(bg="#2C3E50")
        else:
            self.parent.configure(bg="#F9F9F9")

        messagebox.showinfo(
            "Settings Saved",
            f"✅ Company: {self.settings['company_name']}\n📁 DB: {self.settings['db_path']}\n"
            f"🎨 Theme: {self.settings['theme']}\n🔑 Username & Password saved!"
        )
        self.win.destroy()
