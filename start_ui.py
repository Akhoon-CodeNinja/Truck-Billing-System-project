"""
start_ui.py
Modern Dashboard UI for Truck Billing Management System (TBMS)
Author: Dilawer Khan
"""

import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import math
import json
from datetime import datetime

import ui_main
import database
import utils
from ui_settings import SettingsWindow, load_settings
from ui_load_bill import view_existing_bill as load_bill_ui
from ui_new_bill import open_new_bill as new_bill_ui


class StartUI:
    def __init__(self, root):
        self.root = root
        self.after_id = None
        self.settings = load_settings()
        self.conn = database.get_connection()
        self.root.title("App Dashboard - Truck Billing Management System")
        self.root.state("zoomed")
        self.root.resizable(True, True)

        # When window closes → stop animation safely
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        # --- Background Canvas ---
        self.canvas = tk.Canvas(self.root, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.color_phase = 0
        self.after_id = None
        self.animate_bg()

        # --- Foreground Frame ---
        self.main_frame = tk.Frame(self.canvas, bg="white")
        self.main_frame.place(relx=0.05, rely=0.05, relwidth=0.9, relheight=0.9)

        # --- Header ---
        header = tk.Frame(self.main_frame, bg="#FFFFFF", height=150)
        header.pack(fill="x")

        try:
            logo_img = Image.open("logo.png")
            logo_img = logo_img.resize((1000, 200))
            self.logo = ImageTk.PhotoImage(logo_img)
            tk.Label(header, image=self.logo, bg="#FFFFFF").pack(pady=5)
        except Exception:
            tk.Label(header, text="🚛", font=("Segoe UI Emoji", 40), bg="#FFFFFF").pack(pady=5)

        tk.Label(header, text="Truck Billing Management System",
                 font=("Segoe UI", 20, "bold", "underline"), fg="black", bg="#FFFFFF").pack(anchor="center", pady=2)
        tk.Label(header, text="Dashboard",
                 font=("Segoe UI", 14, "italic", "underline"), fg="black", bg="#FFFFFF").pack(anchor="center", pady=2)

        # --- Buttons ---
        btn_frame = tk.Frame(self.main_frame, bg="#FFFFFF")
        btn_frame.pack(expand=True, pady=5)

        self.create_action_button(btn_frame, "🧾  Create New Bill", "#27AE60", self.open_new_bill).pack(pady=4, ipady=2)
        self.create_action_button(btn_frame, "📚  View Existing Bills", "#2980B9", lambda: load_bill_ui(self.root)).pack(pady=4, ipady=2)
        self.create_action_button(btn_frame, "⚙️  Settings", "#E67E22", self.open_settings).pack(pady=4, ipady=2)
        self.create_action_button(btn_frame, "📤  Export All Bills", "#8E44AD", self.export_all).pack(pady=4, ipady=2)
        self.create_action_button(btn_frame, "🚪  Exit", "#C0392B", self.on_exit).pack(pady=4, ipady=2)


        # --- Stats ---
        stats_frame = tk.Frame(self.main_frame, bg="#FFFFFF")
        stats_frame.pack(side="bottom", fill="x", pady=40)
        stats_frame.columnconfigure(0, weight=1)
        stats_frame.columnconfigure(1, weight=1)
        stats_frame.columnconfigure(2, weight=1)

        bills = database.search_bills(self.conn)
        total_bills = len(bills)
        total_amount = sum(b["total_amount"] for b in bills)
        total_tax = sum(b["total_tax"] for b in bills)

        self.create_stat_card(stats_frame, "📦 Total Bills", total_bills, "#AED6F1", 0)
        self.create_stat_card(stats_frame, "💰 Total Freight + Tax", f"Rs. {total_amount:,.0f}", "#A9DFBF", 1)
        self.create_stat_card(stats_frame, "📊 Total Tax", f"Rs. {total_tax:,.0f}", "#D2B4DE", 2)

        # --- Footer ---
        footer = tk.Frame(self.main_frame, bg="#E5E8E8", height=50)
        footer.pack(fill="x", side="bottom")
        tk.Label(
            footer,
            text="Developed by Dilawer Khan © 2025",
            font=("Segoe UI", 12, "bold"),
            fg="black",
            bg="#E5E8E8"
        ).pack(fill="both", expand=True)

    # ----------------- BACKGROUND ANIMATION -----------------
    def animate_bg(self):
        try:
            if not self.root.winfo_exists():
                return  # stop if window destroyed

            self.canvas.delete("all")
            width = self.root.winfo_width()
            height = self.root.winfo_height()

            phase = self.color_phase
            color1 = self._color_shift("#2980B9", phase)
            color2 = self._color_shift("#6DD5FA", phase + 50)

            for i in range(height):
                r1, g1, b1 = self.root.winfo_rgb(color1)
                r2, g2, b2 = self.root.winfo_rgb(color2)
                r = int(r1 + (r2 - r1) * i / height) >> 8
                g = int(g1 + (g2 - g1) * i / height) >> 8
                b = int(b1 + (b2 - b1) * i / height) >> 8
                color = f"#{r:02x}{g:02x}{b:02x}"
                self.canvas.create_line(0, i, width, i, fill=color)

            self.color_phase = (self.color_phase + 2) % 360
            self.after_id = self.root.after(50, self.animate_bg)

        except tk.TclError:
            # cancel animation safely
            if self.after_id:
                try:
                    self.root.after_cancel(self.after_id)
                except:
                    pass
            return



    def _color_shift(self, hex_color, phase):
        hex_color = hex_color.lstrip("#")
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        r = min(255, max(0, int(r + 40 * math.sin(math.radians(phase)))))
        g = min(255, max(0, int(g + 40 * math.sin(math.radians(phase + 120)))))
        b = min(255, max(0, int(b + 40 * math.sin(math.radians(phase + 240)))))
        return f"#{r:02x}{g:02x}{b:02x}"

    # ----------------- BUTTON HELPERS -----------------
    def create_stat_card(self, parent, title, value, color, col):
        frame = tk.Frame(parent, bg=color, width=280, height=110,
                         highlightbackground="#FFFFFF", highlightthickness=1)
        frame.grid(row=0, column=col, padx=30)
        frame.pack_propagate(False)
        tk.Label(frame, text=title, font=("Segoe UI", 11, "bold"), fg="black", bg=color).pack(pady=8)
        tk.Label(frame, text=value, font=("Segoe UI", 16, "bold"), fg="black", bg=color).pack()

    def create_action_button(self, parent, text, bg_color, command):
        btn = tk.Button(
            parent,
            text=text,
            bg=bg_color,
            fg="white",
            font=("Segoe UI", 12, "bold"),
            padx=12,
            pady=10,
            relief="flat",
            command=command,
            activebackground=bg_color,
            activeforeground="white"
        )
        btn.configure(width=30)
        return btn

    # ----------------- BILL CREATION -----------------
    def open_new_bill(self):
        month_window = tk.Toplevel(self.root)
        month_window.title("New Bill Details")
        month_window.geometry("700x700")
        month_window.resizable(True, True)
        month_window.configure(bg="#FFFFFF")

        tk.Label(month_window, text="Select Month:", font=("Arial", 10, "bold"), bg="#FFFFFF").pack(pady=5)
        month_var = tk.StringVar()
        months = ["January", "February", "March", "April", "May", "June",
                  "July", "August", "September", "October", "November", "December"]
        month_combo = ttk.Combobox(month_window, textvariable=month_var, values=months, state="readonly", font=("Arial", 10))
        month_combo.pack(pady=5)
        month_combo.current(0)

        tk.Label(month_window, text="Enter Year:", font=("Arial", 10, "bold"), bg="#FFFFFF").pack(pady=5)
        year_var = tk.StringVar(value=str(datetime.now().year))
        ttk.Entry(month_window, textvariable=year_var, font=("Arial", 10)).pack(pady=5)

        tk.Label(month_window, text="Enter Truck Number:", font=("Arial", 10, "bold"), bg="#FFFFFF").pack(pady=5)
        truck_var = tk.StringVar()
        ttk.Entry(month_window, textvariable=truck_var, font=("Arial", 10)).pack(pady=5)

        tk.Label(month_window, text="Enter Rate (Rs per ton):", font=("Arial", 10, "bold"), bg="#FFFFFF").pack(pady=5)
        rate_var = tk.StringVar()
        ttk.Entry(month_window, textvariable=rate_var, font=("Arial", 10)).pack(pady=5)

        def proceed():
            month = month_var.get()
            year = year_var.get()
            truck = truck_var.get().strip()
            rate = rate_var.get().strip()

            if not month or not year or not truck or not rate:
                messagebox.showwarning("Warning", "Please fill all fields.")
                return

            try:
                rate = float(rate)
            except ValueError:
                messagebox.showerror("Invalid", "Please enter a valid numeric rate.")
                return

            # Close background safely
            if self.after_id:
                self.root.after_cancel(self.after_id)

            month_window.destroy()
            self.root.destroy()
            self.open_main_ui(month, year, truck, rate)

        ttk.Button(month_window, text="Continue", command=proceed).pack(pady=15)

    def open_main_ui(self, month, year, truck_number, rate):
        root_main = tk.Tk()
        ui_main.TBMSApp(root_main, selected_month=month,
                        selected_year=year,
                        truck_number=truck_number,
                        rate=rate)
        root_main.mainloop()

    # ----------------- OTHER ACTIONS -----------------
    def open_settings(self):
        SettingsWindow(self.root)

    def export_all(self):
        messagebox.showinfo("Export", "Feature under development — will export all bills to Excel.")

    def back_to_dashboard(self, current_window):
        current_window.destroy()
        root = tk.Tk()
        StartUI(root)
        root.mainloop()

    def on_close(self):
        """Safely stop animation and close."""
        if hasattr(self, "after_id") and self.after_id:
            try:
                self.root.after_cancel(self.after_id)
            except tk.TclError:
                pass
        self.after_id = None
        self.root.destroy()

    def on_exit(self):
        """Safely stop animation and close app."""
        if hasattr(self, "after_id") and self.after_id:
            try:
                self.root.after_cancel(self.after_id)
            except tk.TclError:
                pass
        self.after_id = None
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    StartUI(root)
    root.mainloop()
        