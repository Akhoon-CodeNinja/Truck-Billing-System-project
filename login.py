import tkinter as tk
from tkinter import ttk, messagebox
from start_ui import StartUI
from ui_settings import load_settings

class LoginWindow:
    def __init__(self):
        self.settings = load_settings()
        self.username = self.settings.get("username", "admin")
        self.password = self.settings.get("password", "1234")

        self.root = tk.Tk()
        self.root.title("TBMS Login")
        self.root.geometry("720x480")
        self.root.minsize(600, 400)
        self.root.configure(bg="#2980B9")
        self.root.attributes('-alpha', 0.0)

        # --- Canvas for animated background ---
        self.canvas = tk.Canvas(self.root, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.root.bind("<Configure>", self.resize_bg)

        # Gradient animation variables
        self.color_phase = 0  # phase for animation

        # --- Login Card ---
        self.card_frame = tk.Frame(self.canvas, bg="white", bd=0)
        self.card_frame.place(relx=0.25, rely=0.15, relwidth=0.5, relheight=0.7)

        # --- Header ---
        tk.Label(self.card_frame, text="🚛 TBMS Login", font=("Segoe UI", 20, "bold"),
                 bg="white", fg="#2C3E50").pack(pady=(30, 10))
        tk.Label(self.card_frame, text="Enter your credentials", font=("Segoe UI", 11),
                 bg="white", fg="#000000").pack(pady=(0, 20))

        # --- Username ---
        tk.Label(self.card_frame, text="Username", font=("Segoe UI", 10, "bold"),
                 bg="white", anchor="w").pack(fill="x", padx=30)
        self.username_var = tk.StringVar()
        ttk.Entry(self.card_frame, textvariable=self.username_var).pack(padx=30, pady=(0, 15), fill="x")

        # --- Password ---
        tk.Label(self.card_frame, text="Password", font=("Segoe UI", 10, "bold"),
                 bg="white", anchor="w").pack(fill="x", padx=30)
        self.password_var = tk.StringVar()
        self.password_entry = ttk.Entry(self.card_frame, textvariable=self.password_var, show="*")
        self.password_entry.pack(padx=30, pady=(0, 5), fill="x")

        # --- Show/Hide password ---
        self.show_pass_btn = tk.Button(self.card_frame, text="👁️", bg="white", relief="flat",
                                       command=self.toggle_password)
        self.show_pass_btn.place(relx=0.85, rely=0.33, relwidth=0.1, relheight=0.06)

        # --- Login Button ---
        self.login_btn = tk.Button(self.card_frame, text="Login", font=("Segoe UI", 12, "bold"),
                                   bg="#27AE60", fg="white", activebackground="#2ECC71",
                                   activeforeground="white", relief="flat", command=self.verify_login)
        self.login_btn.pack(pady=(20, 10), ipadx=10, ipady=5)
        self.login_btn.bind("<Enter>", lambda e: self.login_btn.config(bg="#2ECC71"))
        self.login_btn.bind("<Leave>", lambda e: self.login_btn.config(bg="#27AE60"))

        # --- Footer ---
        tk.Label(self.card_frame, text="Developed by Dilawer Khan © 2025", font=("Segoe UI", 9),
                 bg="white", fg="#000000").pack(side="bottom", pady=10)

        # --- Start animations ---
        self.fade_in()
        self.animate_bg()

        self.root.mainloop()

    # --- Responsive animated background ---
    def resize_bg(self, event=None):
        self.width = self.root.winfo_width()
        self.height = self.root.winfo_height()

    def animate_bg(self):
        self.canvas.delete("all")
        self.width = self.root.winfo_width()
        self.height = self.root.winfo_height()

        # Animate two colors using sinusoidal shifts
        import math
        phase = self.color_phase
        color1 = self._color_shift("#2980B9", phase)
        color2 = self._color_shift("#6DD5FA", phase + 50)

        for i in range(self.height):
            r1, g1, b1 = self.root.winfo_rgb(color1)
            r2, g2, b2 = self.root.winfo_rgb(color2)
            r = int(r1 + (r2 - r1) * i / self.height) >> 8
            g = int(g1 + (g2 - g1) * i / self.height) >> 8
            b = int(b1 + (b2 - b1) * i / self.height) >> 8
            color = f"#{r:02x}{g:02x}{b:02x}"
            self.canvas.create_line(0, i, self.width, i, fill=color)

        self.color_phase += 2  # move phase
        if self.color_phase > 360:
            self.color_phase = 0
        self.root.after(50, self.animate_bg)

    def _color_shift(self, hex_color, phase):
        """Shift color brightness using sine wave"""
        import math
        hex_color = hex_color.lstrip("#")
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        r = min(255, max(0, int(r + 40 * math.sin(math.radians(phase)))))
        g = min(255, max(0, int(g + 40 * math.sin(math.radians(phase + 120)))))
        b = min(255, max(0, int(b + 40 * math.sin(math.radians(phase + 240)))))
        return f"#{r:02x}{g:02x}{b:02x}"

    # --- Toggle password ---
    def toggle_password(self):
        if self.password_entry.cget("show") == "":
            self.password_entry.config(show="*")
        else:
            self.password_entry.config(show="")

    # --- Fade-in window ---
    def fade_in(self, alpha=0.0):
        alpha += 0.05
        if alpha > 1.0:
            alpha = 1.0
        self.root.attributes('-alpha', alpha)
        if alpha < 1.0:
            self.root.after(30, lambda: self.fade_in(alpha))

    # --- Verify login ---
    def verify_login(self):
        if self.username_var.get() == self.username and self.password_var.get() == self.password:
            self.root.destroy()
            dashboard_root = tk.Tk()
            StartUI(dashboard_root)
            dashboard_root.mainloop()
        else:
            messagebox.showerror("Login Failed", "Invalid username or password!")

if __name__ == "__main__":
    LoginWindow()
