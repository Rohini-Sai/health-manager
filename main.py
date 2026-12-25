
import customtkinter as ctk
from tkinter import messagebox, filedialog
from datetime import datetime
import csv
import sqlite3
import math
import tkinter as tk
from pathlib import Path
from PIL import Image

from database import (
    initialize_database,
    add_water_log, get_today_water_total, get_today_water_logs,
    add_sleep_log, get_today_sleep_logs, get_sleep_history,
    add_activity_log, get_activity_history, get_today_activity_total,
    add_food_log, get_food_history, get_today_food_logs,
    add_medicine_reminder, get_medicine_history,
    get_due_medicine_reminders, mark_medicine_reminder_notified
)
from authentication import register_user, authenticate_user

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")


class HealthManager:

    def __init__(self, app):
        self.app = app
        self.app.title("Personal Health Manager")
        self.app.geometry("1100x700")
        self.app.minsize(900, 600)
        initialize_database()
        self.current_user = None
        self.reminder_check_id = None
        self.walk_animation_id = None
        self.walk_phase = 0
        self.health_animation_id = None
        self.health_pulse_phase = 0
        self.initialize_step_storage()
        self.show_login()

    def clear_screen(self):
        if self.health_animation_id is not None:
            try:
                self.app.after_cancel(self.health_animation_id)
            except Exception:
                pass
            self.health_animation_id = None
        if self.walk_animation_id is not None:
            try:
                self.app.after_cancel(self.walk_animation_id)
            except Exception:
                pass
            self.walk_animation_id = None
        for widget in self.app.winfo_children():
            widget.destroy()

    def make_label(self, parent, text, size=14, bold=False, color="#294B35"):
        return ctk.CTkLabel(
            parent,
            text=text,
            font=("Arial", size, "bold" if bold else "normal"),
            text_color=color
        )

    # LOGIN AND REGISTRATION - BOTANICAL CARD DESIGN
    def show_login(self):
        self.clear_screen()
        self.app.configure(fg_color="#EAF1E8")

        # Small brand header
        header = ctk.CTkFrame(self.app, fg_color="transparent")
        header.pack(fill="x", padx=55, pady=(24, 0))
        ctk.CTkLabel(
            header, text="✚  WELLNEST", font=("Arial", 18, "bold"),
            text_color="#31583D"
        ).pack(side="left")
        ctk.CTkLabel(
            header, text="YOUR PERSONAL WELLNESS COMPANION",
            font=("Arial", 10, "bold"), text_color="#829486"
        ).pack(side="right")

        # Centered card, with a decorative green header band.
        card = ctk.CTkFrame(
            self.app, fg_color="white", corner_radius=28,
            border_width=1, border_color="#DCE7D9", width=510, height=535
        )
        card.place(relx=0.5, rely=0.53, anchor="center")
        card.pack_propagate(False)

        band = ctk.CTkFrame(card, fg_color="#426B4B", corner_radius=22, height=125)
        band.pack(fill="x", padx=10, pady=10)
        band.pack_propagate(False)
        ctk.CTkLabel(
            band, text="♥", font=("Arial", 39, "bold"), text_color="#F4F8EE"
        ).pack(pady=(12, 0))
        ctk.CTkLabel(
            band, text="A calmer way to care for yourself",
            font=("Arial", 17, "bold"), text_color="white"
        ).pack(pady=(2, 0))

        ctk.CTkLabel(
            card, text="Welcome back", font=("Arial", 27, "bold"),
            text_color="#294B35"
        ).pack(pady=(19, 4))
        ctk.CTkLabel(
            card, text="Sign in to continue to your wellness dashboard.",
            font=("Arial", 13), text_color="#819083"
        ).pack(pady=(0, 20))

        ctk.CTkLabel(card, text="USERNAME", font=("Arial", 10, "bold"),
                     text_color="#526A55").pack(anchor="w", padx=78, pady=(0, 5))
        self.username_entry = ctk.CTkEntry(
            card, width=350, height=44, corner_radius=12,
            border_color="#D5E1D2", fg_color="#F7FAF5",
            placeholder_text="Your username"
        )
        self.username_entry.pack(pady=(0, 13))

        ctk.CTkLabel(card, text="PASSWORD", font=("Arial", 10, "bold"),
                     text_color="#526A55").pack(anchor="w", padx=78, pady=(0, 5))
        self.password_entry = ctk.CTkEntry(
            card, width=350, height=44, corner_radius=12,
            border_color="#D5E1D2", fg_color="#F7FAF5",
            placeholder_text="Your password", show="*"
        )
        self.password_entry.pack(pady=(0, 20))

        ctk.CTkButton(
            card, text="SIGN IN  →", width=350, height=46,
            corner_radius=13, fg_color="#426B4B", hover_color="#31583D",
            font=("Arial", 14, "bold"), command=self.login
        ).pack(pady=(0, 10))
        ctk.CTkButton(
            card, text="Create a new account", width=350, height=42,
            corner_radius=13, fg_color="#EAF1E8", hover_color="#DDE9DA",
            text_color="#31583D", font=("Arial", 13, "bold"),
            command=self.show_register
        ).pack()
        ctk.CTkLabel(
            self.app, text="WATER  •  SLEEP  •  MOVEMENT  •  WELLNESS",
            font=("Arial", 10, "bold"), text_color="#829486"
        ).pack(side="bottom", pady=18)

    def show_register(self):
        self.clear_screen()
        self.app.configure(fg_color="#EAF1E8")

        header = ctk.CTkFrame(self.app, fg_color="transparent")
        header.pack(fill="x", padx=55, pady=(18, 0))
        ctk.CTkLabel(
            header, text="✚  WELLNEST", font=("Arial", 18, "bold"),
            text_color="#31583D"
        ).pack(side="left")
        ctk.CTkLabel(
            header, text="START WITH A FEW SIMPLE DETAILS",
            font=("Arial", 10, "bold"), text_color="#829486"
        ).pack(side="right")

        card = ctk.CTkFrame(
            self.app, fg_color="white", corner_radius=28,
            border_width=1, border_color="#DCE7D9", width=530, height=610
        )
        card.place(relx=0.5, rely=0.53, anchor="center")
        card.pack_propagate(False)

        band = ctk.CTkFrame(card, fg_color="#426B4B", corner_radius=22, height=105)
        band.pack(fill="x", padx=10, pady=10)
        band.pack_propagate(False)
        ctk.CTkLabel(
            band, text="🌿  YOUR WELLNESS JOURNEY",
            font=("Arial", 20, "bold"), text_color="white"
        ).pack(expand=True)

        ctk.CTkLabel(
            card, text="Create your account", font=("Arial", 25, "bold"),
            text_color="#294B35"
        ).pack(pady=(12, 3))
        ctk.CTkLabel(
            card, text="Your personal space for everyday wellness records.",
            font=("Arial", 12), text_color="#819083"
        ).pack(pady=(0, 15))

        fields = [
            ("FULL NAME", "Enter your full name", "name_entry", False),
            ("USERNAME", "Choose a username", "new_username_entry", False),
            ("PASSWORD", "At least 8 characters", "new_password_entry", True),
        ]
        for label, placeholder, attr, secret in fields:
            ctk.CTkLabel(card, text=label, font=("Arial", 10, "bold"),
                         text_color="#526A55").pack(anchor="w", padx=82, pady=(5, 4))
            entry = ctk.CTkEntry(
                card, width=360, height=43, corner_radius=12,
                border_color="#D5E1D2", fg_color="#F7FAF5",
                placeholder_text=placeholder, show="*" if secret else ""
            )
            entry.pack(pady=(0, 8))
            setattr(self, attr, entry)

        ctk.CTkButton(
            card, text="CREATE ACCOUNT  →", width=360, height=46,
            corner_radius=13, fg_color="#426B4B", hover_color="#31583D",
            font=("Arial", 14, "bold"), command=self.register
        ).pack(pady=(8, 9))
        ctk.CTkButton(
            card, text="←  Back to sign in", width=360, height=40,
            corner_radius=13, fg_color="#EAF1E8", hover_color="#DDE9DA",
            text_color="#31583D", font=("Arial", 13, "bold"),
            command=self.show_login
        ).pack()

    def register(self):
        success, message = register_user(
            self.name_entry.get().strip(),
            self.new_username_entry.get().strip(),
            self.new_password_entry.get()
        )

        if success:
            messagebox.showinfo("Success", message)
            self.show_login()
        else:
            messagebox.showerror("Registration", message)

    def login(self):
        user = authenticate_user(
            self.username_entry.get().strip(),
            self.password_entry.get()
        )

        if user:
            self.current_user = user
            self.show_dashboard()
            self.schedule_reminder_check()
        else:
            messagebox.showerror(
                "Login Failed", "Incorrect username or password."
            )

    # SIDEBAR AND LAYOUT
    def create_sidebar(self):
        sidebar = ctk.CTkFrame(self.app, width=220, fg_color="#E7EEE4", corner_radius=0)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        ctk.CTkLabel(sidebar, text="♥", font=("Arial", 42, "bold"), text_color="#527A55").pack(pady=(25, 0))
        ctk.CTkLabel(sidebar, text="PERSONAL HEALTH MANAGER", font=("Arial", 15, "bold"), text_color="#294B35").pack(pady=(5, 8))
        ctk.CTkLabel(sidebar, text="Healthy Mind  •  Happy Life", font=("Arial", 10), text_color="#718775").pack(pady=(0, 25))
        items = [
            ("⌂   Dashboard", self.show_dashboard),
            ("💧  Water Tracker", self.show_water_tracker),
            ("☾   Sleep Tracker", self.show_sleep_tracker),
            ("✦   Activity Tracker", self.show_activity_tracker),
            ("👟  Step Counter", self.show_step_counter),
            ("♧   Food Journal", self.show_food_journal),
            ("＋  Medicine", self.show_medicine),
            ("▥   Health Reports", self.show_health_reports)
        ]
        for label, command in items:
            ctk.CTkButton(sidebar, text=label, height=42, anchor="w", fg_color="transparent",
                          hover_color="#D2E0D0", text_color="#34563D", font=("Arial", 12, "bold"),
                          corner_radius=10, command=command).pack(fill="x", padx=12, pady=4)
        ctk.CTkLabel(sidebar, text="Take care of yourself ♡", font=("Arial", 12, "italic"),
                     text_color="#718775").pack(side="bottom", pady=(0, 10))
        ctk.CTkButton(sidebar, text="↪   Logout", height=40, fg_color="#789477",
                      hover_color="#607D60", text_color="white", command=self.logout).pack(
                          side="bottom", fill="x", padx=14, pady=18)

    def create_content_area(self):
        self.content = ctk.CTkFrame(self.app, fg_color="#F7F7F1", corner_radius=0)
        self.content.pack(side="right", fill="both", expand=True)

    def format_duration(self, minutes):
        return f"{minutes // 60} hours {minutes % 60} minutes"

    # DASHBOARD
    def show_dashboard(self):
        self.clear_screen()
        self.create_sidebar()
        self.create_content_area()

        user_id = self.current_user["id"]
        today = datetime.now().strftime("%A, %d %B %Y")

        # Read only this user's existing records.
        water = get_today_water_total(user_id)
        sleep_logs = get_today_sleep_logs(user_id)
        sleep_minutes = sum(item["duration_minutes"] for item in sleep_logs)
        activity_minutes = get_today_activity_total(user_id)
        food_count = len(get_today_food_logs(user_id))
        medicine_count = len(get_medicine_history(user_id))

        dashboard = ctk.CTkScrollableFrame(
            self.content, fg_color="#F5F6EF", corner_radius=0
        )
        dashboard.pack(fill="both", expand=True)

        # Welcome heading
        heading = ctk.CTkFrame(dashboard, fg_color="transparent")
        heading.pack(fill="x", padx=20, pady=(16, 10))
        self.make_label(
            heading, f"Good to see you, {self.current_user['full_name']}!",
            24, True, "#263F2C"
        ).pack(anchor="w")
        self.make_label(
            heading, "A little care every day goes a long way.",
            12, color="#758477"
        ).pack(anchor="w", pady=(3, 4))
        self.make_label(
            heading, f"▦   {today}", 11, True, "#667967"
        ).pack(anchor="w", pady=(3, 0))

        # Large animated health heartbeat banner at the top of the dashboard.
        health_motion = ctk.CTkFrame(
            dashboard, fg_color="#E7EFDF", corner_radius=18, height=132
        )
        health_motion.pack(fill="x", padx=18, pady=(5, 10))
        health_motion.pack_propagate(False)
        self.health_animation_canvas = tk.Canvas(
            health_motion, height=132, bg="#E7EFDF",
            highlightthickness=0, bd=0
        )
        self.health_animation_canvas.pack(fill="both", expand=True, padx=8, pady=5)
        self.health_pulse_phase = 0
        self.animate_health_header()

        # Nature-photo welcome banner
        hero = ctk.CTkFrame(
            dashboard, fg_color="#E5EBDD", corner_radius=18, height=172
        )
        hero.pack(fill="x", padx=18, pady=(5, 14))
        hero.pack_propagate(False)

        hero_text = ctk.CTkFrame(hero, fg_color="transparent")
        hero_text.pack(side="left", fill="both", expand=True, padx=20, pady=16)
        self.make_label(
            hero_text, "YOUR WELLNESS SPACE", 10, True, "#688267"
        ).pack(anchor="w", pady=(2, 7))
        self.make_label(
            hero_text, "Healthy habits, one day at a time.",
            21, True, "#294B35"
        ).pack(anchor="w")
        self.make_label(
            hero_text, "Keep your daily records organised in one place.",
            11, color="#647765"
        ).pack(anchor="w", pady=(7, 0))
        ctk.CTkButton(
            hero_text, text="View Health Reports   →", width=175, height=32,
            corner_radius=9, fg_color="#527A55", hover_color="#416747",
            text_color="white", font=("Arial", 11, "bold"),
            command=self.show_health_reports
        ).pack(anchor="w", pady=(11, 0))

        image_path = Path(__file__).resolve().parent / "wellness_banner.png"
        self.wellness_banner = None
        if image_path.exists():
            try:
                banner_image = Image.open(image_path).convert("RGB")
                self.wellness_banner = ctk.CTkImage(
                    light_image=banner_image, dark_image=banner_image,
                    size=(310, 172)
                )
                ctk.CTkLabel(
                    hero, text="", image=self.wellness_banner
                ).pack(side="right", padx=(4, 0))
            except Exception:
                pass

        # Today's tracker cards
        self.make_label(
            dashboard, "TODAY'S OVERVIEW", 12, True, "#637765"
        ).pack(anchor="w", padx=21, pady=(2, 6))

        metrics = ctk.CTkFrame(dashboard, fg_color="transparent")
        metrics.pack(fill="x", padx=14, pady=(0, 10))
        for col in range(4):
            metrics.grid_columnconfigure(col, weight=1, uniform="metric")

        metric_data = [
            ("WATER TODAY", f"{water:,} ml", "Recorded intake", "💧", "#DCEFF2", "#258AA5"),
            ("SLEEP TODAY", self.format_duration(sleep_minutes) if sleep_minutes else "Not recorded",
             "Recorded duration", "☾", "#EAE3F5", "#8066A9"),
            ("ACTIVITY TODAY", f"{activity_minutes} min", "Recorded activity", "✦", "#E4EEDC", "#54834E"),
            ("MEALS TODAY", str(food_count), "Food journal entries", "♧", "#F7E8DC", "#B9784C")
        ]

        for col, (title, value, subtitle, symbol, bg, accent) in enumerate(metric_data):
            card = ctk.CTkFrame(
                metrics, fg_color=bg, corner_radius=15, height=126
            )
            card.grid(row=0, column=col, sticky="nsew", padx=5, pady=4)
            card.grid_propagate(False)

            top = ctk.CTkFrame(card, fg_color="transparent")
            top.pack(fill="x", padx=11, pady=(10, 3))
            ctk.CTkLabel(
                top, text=symbol, font=("Arial", 19, "bold"),
                text_color=accent
            ).pack(side="left")
            self.make_label(
                top, title, 9, True, "#657365"
            ).pack(side="right")

            self.make_label(
                card, value, 17, True, "#263F2C"
            ).pack(anchor="w", padx=12, pady=(8, 1))
            self.make_label(
                card, subtitle, 9, color="#718071"
            ).pack(anchor="w", padx=12)

            ctk.CTkFrame(
                card, fg_color=accent, height=5, corner_radius=4
            ).pack(fill="x", padx=12, pady=(12, 0))

        # Quick actions
        self.make_label(
            dashboard, "⚡  QUICK ACTIONS", 16, True, "#304A35"
        ).pack(anchor="w", padx=21, pady=(8, 7))

        actions = ctk.CTkFrame(dashboard, fg_color="transparent")
        actions.pack(fill="x", padx=14, pady=(0, 12))
        action_items = [
            ("💧  Log Water", self.show_water_tracker, "#E1F0F1", "#347E8C"),
            ("☾  Log Sleep", self.show_sleep_tracker, "#ECE6F5", "#76619A"),
            ("✦  Add Activity", self.show_activity_tracker, "#E5EEDC", "#557B4F"),
            ("♧  Add Food", self.show_food_journal, "#F7E9DE", "#A96F48"),
            ("＋  Add Medicine", self.show_medicine, "#F5E6E4", "#A45E55"),
            ("▥  View Reports", self.show_health_reports, "#E5EDDF", "#527A55")
        ]
        for col in range(6):
            actions.grid_columnconfigure(col, weight=1, uniform="actions")
        for col, (label, command, bg, fg) in enumerate(action_items):
            ctk.CTkButton(
                actions, text=label, height=43, corner_radius=11,
                fg_color=bg, hover_color="#D6E2D2", text_color=fg,
                font=("Arial", 10, "bold"), command=command
            ).grid(row=0, column=col, sticky="ew", padx=4, pady=3)

        # Three lower information panels
        lower = ctk.CTkFrame(dashboard, fg_color="transparent")
        lower.pack(fill="x", padx=14, pady=(0, 20))
        for col in range(3):
            lower.grid_columnconfigure(col, weight=1, uniform="lower")

        summary = ctk.CTkFrame(
            lower, fg_color="white", corner_radius=15,
            border_width=1, border_color="#E5EADF"
        )
        summary.grid(row=0, column=0, sticky="nsew", padx=5, pady=4)
        ctk.CTkLabel(
            summary, text="▥  YOUR TODAY'S SUMMARY", anchor="w",
            font=("Arial", 12, "bold"), text_color="white",
            fg_color="#527A55", corner_radius=9, height=38
        ).pack(fill="x", padx=8, pady=(8, 10))
        summary_rows = [
            ("Water entries", str(len(get_today_water_logs(user_id)))),
            ("Sleep records", str(len(sleep_logs))),
            ("Activity time", f"{activity_minutes} min"),
            ("Food entries", str(food_count))
        ]
        for label, value in summary_rows:
            line = ctk.CTkFrame(summary, fg_color="#F2F5EE", corner_radius=8)
            line.pack(fill="x", padx=10, pady=4)
            self.make_label(line, label, 10, color="#68776A").pack(
                side="left", padx=9, pady=9
            )
            self.make_label(line, value, 11, True, "#345B3A").pack(
                side="right", padx=9, pady=9
            )
        self.make_label(
            summary, "Your entries are private to your account.",
            9, color="#879187"
        ).pack(anchor="w", padx=12, pady=(8, 12))

        medicine = ctk.CTkFrame(
            lower, fg_color="#FFFDFC", corner_radius=15,
            border_width=1, border_color="#EEE5DF"
        )
        medicine.grid(row=0, column=1, sticky="nsew", padx=5, pady=4)
        ctk.CTkLabel(
            medicine, text="＋  MEDICINE REMINDERS", anchor="w",
            font=("Arial", 12, "bold"), text_color="white",
            fg_color="#648563", corner_radius=9, height=38
        ).pack(fill="x", padx=8, pady=(8, 12))
        ctk.CTkLabel(
            medicine, text="💊", font=("Arial", 34),
            text_color="#66845D"
        ).pack(pady=(8, 3))
        self.make_label(
            medicine, f"{medicine_count} saved reminder(s)",
            15, True, "#344E38"
        ).pack(pady=(2, 4))
        self.make_label(
            medicine, "Manage the reminders you have entered.",
            10, color="#788478"
        ).pack(padx=8, pady=(0, 12))
        ctk.CTkButton(
            medicine, text="Open Medicine Reminders  →",
            height=34, corner_radius=9, fg_color="#648563",
            hover_color="#527451", command=self.show_medicine
        ).pack(fill="x", padx=12, pady=(0, 13))

        inspiration = ctk.CTkFrame(
            lower, fg_color="#E7EFDF", corner_radius=15
        )
        inspiration.grid(row=0, column=2, sticky="nsew", padx=5, pady=4)
        ctk.CTkLabel(
            inspiration, text="✦  A LITTLE REMINDER", anchor="w",
            font=("Arial", 12, "bold"), text_color="white",
            fg_color="#527A55", corner_radius=9, height=38
        ).pack(fill="x", padx=8, pady=(8, 12))
        self.make_label(
            inspiration, "Small steps make a difference.",
            17, True, "#34563A"
        ).pack(anchor="w", padx=14, pady=(15, 8))
        self.make_label(
            inspiration, "Keep your records updated, take breaks, "
                         "and make time for the things that help you feel well.",
            11, color="#657765"
        ).pack(anchor="w", padx=14, pady=(0, 12))
        if self.wellness_banner is not None:
            ctk.CTkLabel(
                inspiration, text="", image=self.wellness_banner
            ).pack(fill="x", padx=9, pady=(0, 10))

        # Large step counter and walking animation at the bottom of dashboard.
        self.build_step_panel(dashboard, compact=True)

    # STEP COUNTER - stored separately so existing health records stay untouched.
    def initialize_step_storage(self):
        db_path = Path(__file__).resolve().parent / "database" / "health.db"
        db_path.parent.mkdir(exist_ok=True)
        with sqlite3.connect(db_path) as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS step_logs (
                    user_id INTEGER NOT NULL,
                    step_date TEXT NOT NULL,
                    steps INTEGER NOT NULL DEFAULT 0,
                    PRIMARY KEY (user_id, step_date),
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                )
            """)

    def get_today_steps(self):
        db_path = Path(__file__).resolve().parent / "database" / "health.db"
        today = datetime.now().strftime("%Y-%m-%d")
        with sqlite3.connect(db_path) as connection:
            row = connection.execute(
                "SELECT steps FROM step_logs WHERE user_id=? AND step_date=?",
                (self.current_user["id"], today)
            ).fetchone()
        return row[0] if row else 0

    def get_last_seven_days_steps(self):
        """Return this account's step totals for the last seven calendar days."""
        from datetime import timedelta
        today = datetime.now().date()
        start_date = (today - timedelta(days=6)).strftime("%Y-%m-%d")
        db_path = Path(__file__).resolve().parent / "database" / "health.db"
        with sqlite3.connect(db_path) as connection:
            rows = connection.execute(
                "SELECT step_date, steps FROM step_logs WHERE user_id=? AND step_date>=?",
                (self.current_user["id"], start_date)
            ).fetchall()
        totals = {row[0]: row[1] for row in rows}
        return [
            ((today - timedelta(days=offset)).strftime("%a"),
             totals.get((today - timedelta(days=offset)).strftime("%Y-%m-%d"), 0))
            for offset in range(6, -1, -1)
        ]

    def change_steps(self, amount):
        try:
            amount = int(amount)
            if not 1 <= amount <= 100000:
                raise ValueError
        except (TypeError, ValueError):
            messagebox.showerror("Invalid Steps", "Enter a whole number between 1 and 100000.")
            return

        db_path = Path(__file__).resolve().parent / "database" / "health.db"
        today = datetime.now().strftime("%Y-%m-%d")
        with sqlite3.connect(db_path) as connection:
            connection.execute("""
                INSERT INTO step_logs (user_id, step_date, steps)
                VALUES (?, ?, ?)
                ON CONFLICT(user_id, step_date)
                DO UPDATE SET steps = steps + excluded.steps
            """, (self.current_user["id"], today, amount))
        self.refresh_step_display()

    def reset_steps(self):
        if not messagebox.askyesno("Reset Today's Steps", "Set today's step count back to zero?"):
            return
        db_path = Path(__file__).resolve().parent / "database" / "health.db"
        today = datetime.now().strftime("%Y-%m-%d")
        with sqlite3.connect(db_path) as connection:
            connection.execute(
                "UPDATE step_logs SET steps=0 WHERE user_id=? AND step_date=?",
                (self.current_user["id"], today)
            )
        self.refresh_step_display()

    def build_step_panel(self, parent, compact=False):
        panel = ctk.CTkFrame(parent, fg_color="#E7EFDF", corner_radius=18)
        panel.pack(fill="x", padx=16 if compact else 35, pady=(8, 22))

        left = ctk.CTkFrame(panel, fg_color="transparent")
        left.pack(side="left", fill="both", expand=True, padx=22, pady=18)
        self.make_label(left, "👟  DAILY STEP COUNTER", 12, True, "#648263").pack(anchor="w")
        self.step_value_label = self.make_label(left, f"{self.get_today_steps():,}", 34, True, "#294B35")
        self.step_value_label.pack(anchor="w", pady=(7, 0))
        self.make_label(left, "steps recorded today", 11, color="#718775").pack(anchor="w", pady=(0, 12))

        controls = ctk.CTkFrame(left, fg_color="transparent")
        controls.pack(anchor="w", pady=(2, 0))
        self.step_add_entry = ctk.CTkEntry(controls, width=135, height=36, placeholder_text="Steps to add")
        self.step_add_entry.pack(side="left", padx=(0, 8))
        ctk.CTkButton(controls, text="＋ Add Steps", width=115, height=36,
                      fg_color="#527A55", hover_color="#416747",
                      command=self.add_steps_from_entry).pack(side="left", padx=(0, 8))
        ctk.CTkButton(controls, text="+500", width=65, height=36,
                      fg_color="#8BA486", hover_color="#718D6C",
                      command=lambda: self.change_steps(500)).pack(side="left")

        animation_box = ctk.CTkFrame(panel, fg_color="#F7F8F1", corner_radius=14)
        animation_box.pack(side="right", padx=18, pady=14)
        self.walk_canvas = tk.Canvas(animation_box, width=250, height=150,
                                     bg="#F7F8F1", highlightthickness=0)
        self.walk_canvas.pack(padx=5, pady=3)
        self.walk_phase = 0
        self.animate_walker()

    def add_steps_from_entry(self):
        amount = self.step_add_entry.get().strip()
        self.change_steps(amount)
        self.step_add_entry.delete(0, "end")

    def refresh_step_display(self):
        if hasattr(self, "step_value_label") and self.step_value_label.winfo_exists():
            self.step_value_label.configure(text=f"{self.get_today_steps():,}")
        if hasattr(self, "weekly_steps_canvas") and self.weekly_steps_canvas.winfo_exists():
            self.draw_weekly_steps_chart()

    def build_weekly_steps_chart(self, parent):
        chart_card = ctk.CTkFrame(parent, fg_color="white", corner_radius=16)
        chart_card.pack(fill="x", padx=35, pady=(2, 22))
        self.make_label(chart_card, "YOUR LAST 7 DAYS", 16, True, "#294B35").pack(
            anchor="w", padx=18, pady=(15, 2)
        )
        self.make_label(chart_card, "A simple view of the steps you recorded each day.",
                        11, color="#718775").pack(anchor="w", padx=18, pady=(0, 8))
        self.weekly_steps_canvas = tk.Canvas(
            chart_card, height=205, bg="white", highlightthickness=0
        )
        self.weekly_steps_canvas.pack(fill="x", padx=12, pady=(0, 12))
        self.weekly_steps_canvas.bind("<Configure>", lambda event: self.draw_weekly_steps_chart())
        self.draw_weekly_steps_chart()

    def draw_weekly_steps_chart(self):
        canvas = getattr(self, "weekly_steps_canvas", None)
        if canvas is None or not canvas.winfo_exists():
            return
        canvas.delete("all")
        data = self.get_last_seven_days_steps()
        width = max(canvas.winfo_width(), 420)
        height = 205
        left, right, top, bottom = 42, width - 18, 18, 164
        max_steps = max([value for _, value in data] + [1000])
        scale_max = max(1000, int(math.ceil(max_steps / 1000.0) * 1000))
        canvas.create_line(left, bottom, right, bottom, fill="#DCE6D8", width=2)
        slot = (right - left) / 7
        bar_width = min(34, slot * 0.55)
        for index, (day, value) in enumerate(data):
            center = left + slot * (index + 0.5)
            bar_height = (value / scale_max) * (bottom - top)
            y1 = bottom - bar_height
            fill = "#527A55" if index == 6 else "#A9C3A3"
            canvas.create_rectangle(center - bar_width / 2, y1, center + bar_width / 2,
                                    bottom, fill=fill, outline="", width=0)
            canvas.create_text(center, max(top + 7, y1 - 10), text=f"{value:,}" if value else "0",
                               fill="#526653", font=("Arial", 8, "bold"))
            canvas.create_text(center, 184, text=day, fill="#718775", font=("Arial", 9))

    def animate_health_header(self):
        canvas = getattr(self, "health_animation_canvas", None)
        if canvas is None or not canvas.winfo_exists():
            return

        canvas.delete("all")
        width = max(canvas.winfo_width(), 500)
        height = max(canvas.winfo_height(), 120)
        phase = self.health_pulse_phase
        pulse = 1 + 0.13 * max(0, math.sin(phase * 1.7))
        heart_size = int(45 * pulse)
        heart_x, heart_y = 78, height // 2

        canvas.create_text(heart_x, heart_y, text="♥",
                           font=("Arial", heart_size, "bold"),
                           fill="#D96B78")
        canvas.create_text(heart_x, 17, text="HEALTH IN MOTION",
                           font=("Arial", 9, "bold"), fill="#648263")
        canvas.create_text(heart_x, height - 13, text="A little care every day",
                           font=("Arial", 9), fill="#718775")

        # ECG-style pulse line with a moving highlight. Keep space on the
        # right for the additional animated water-and-leaf wellness motif.
        left, right = 145, width - 145
        mid = height // 2
        span = max(100, right - left)
        points = [left, mid, left + span * 0.22, mid,
                  left + span * 0.29, mid - 13,
                  left + span * 0.34, mid + 22,
                  left + span * 0.40, mid - 37,
                  left + span * 0.46, mid, right, mid]
        canvas.create_line(*points, fill="#7D9A7A", width=3,
                           smooth=True, capstyle=tk.ROUND, joinstyle=tk.ROUND)
        dot_x = left + ((phase * 12) % span)
        canvas.create_oval(dot_x - 6, mid - 6, dot_x + 6, mid + 6,
                           fill="#D96B78", outline="")

        # Animated water drop: gently bobs up and down with a ripple below.
        motif_x = width - 86
        drop_y = mid - 7 + math.sin(phase * 1.25) * 9
        drop_points = [motif_x, drop_y - 23,
                       motif_x - 13, drop_y - 3,
                       motif_x - 11, drop_y + 9,
                       motif_x, drop_y + 17,
                       motif_x + 11, drop_y + 9,
                       motif_x + 13, drop_y - 3]
        canvas.create_polygon(*drop_points, smooth=True,
                              fill="#63B6C5", outline="#378D9D", width=1)
        ripple_width = 13 + 5 * (0.5 + 0.5 * math.sin(phase * 1.6))
        canvas.create_arc(motif_x - ripple_width, mid + 20,
                          motif_x + ripple_width, mid + 29,
                          start=0, extent=180, style=tk.ARC,
                          outline="#79B9C1", width=2)

        # A small leaf sways beside the drop to add a second motion.
        leaf_x = width - 42
        leaf_y = mid + math.sin(phase * 0.8) * 5
        leaf_sway = math.sin(phase * 0.8) * 7
        canvas.create_polygon(
            leaf_x, leaf_y,
            leaf_x - 17 + leaf_sway, leaf_y - 17,
            leaf_x - 3 + leaf_sway, leaf_y - 27,
            leaf_x + 12, leaf_y - 13,
            smooth=True, fill="#83A96F", outline="#527A55", width=1
        )
        canvas.create_line(leaf_x - 1, leaf_y - 2,
                           leaf_x - 7 + leaf_sway, leaf_y - 17,
                           fill="#E7EFDF", width=2)
        canvas.create_text(width - 64, height - 13,
                           text="HYDRATE  •  GROW", fill="#718775",
                           font=("Arial", 8, "bold"))

        self.health_pulse_phase += 0.22
        self.health_animation_id = self.app.after(65, self.animate_health_header)

    def animate_walker(self):
        canvas = getattr(self, "walk_canvas", None)
        if canvas is None or not canvas.winfo_exists():
            return
        canvas.delete("all")
        phase = self.walk_phase
        swing = math.sin(phase) * 23
        bounce = abs(math.sin(phase)) * 4
        cx, cy = 125, 65 + bounce
        # Ground and moving footsteps
        canvas.create_line(22, 127, 228, 127, fill="#C7D6C1", width=3)
        for i in range(3):
            x = 35 + ((i * 72 + phase * 18) % 205)
            canvas.create_oval(x, 116, x + 10, 120, fill="#B6C9AF", outline="")
        # Friendly animated walking figure
        canvas.create_oval(cx - 13, cy - 47, cx + 13, cy - 21, fill="#D7A77D", outline="#A97957", width=2)
        canvas.create_line(cx, cy - 20, cx, cy + 23, fill="#527A55", width=10, capstyle=tk.ROUND)
        canvas.create_line(cx, cy - 8, cx - 22 - swing * .35, cy + 12, fill="#527A55", width=6, capstyle=tk.ROUND)
        canvas.create_line(cx, cy - 8, cx + 22 + swing * .35, cy + 10, fill="#527A55", width=6, capstyle=tk.ROUND)
        canvas.create_line(cx, cy + 22, cx - 14 + swing, cy + 56, fill="#6D8066", width=7, capstyle=tk.ROUND)
        canvas.create_line(cx, cy + 22, cx + 14 - swing, cy + 56, fill="#6D8066", width=7, capstyle=tk.ROUND)
        canvas.create_text(125, 12, text="KEEP MOVING", fill="#648263", font=("Arial", 10, "bold"))
        self.walk_phase += 0.22
        self.walk_animation_id = self.app.after(90, self.animate_walker)

    def show_step_counter(self):
        self.clear_screen()
        self.create_sidebar()
        self.create_content_area()
        self.make_label(self.content, "Step Counter", 28, True).pack(anchor="w", padx=35, pady=(30, 5))
        self.make_label(self.content, "Add the steps you have counted. Your total is saved by date and account.",
                        13, color="#718071").pack(anchor="w", padx=35, pady=(0, 14))
        self.build_step_panel(self.content)
        ctk.CTkButton(self.content, text="Reset Today's Count", width=180,
                      fg_color="#A96F63", hover_color="#8E5A50",
                      command=self.reset_steps).pack(anchor="w", padx=35, pady=(0, 15))
        self.build_weekly_steps_chart(self.content)

    def show_water_tracker(self):
        self.clear_screen()
        self.create_sidebar()
        self.create_content_area()

        self.make_label(
            self.content, "Water Tracker", 28, True
        ).pack(anchor="w", padx=35, pady=(30, 15))

        form = ctk.CTkFrame(
            self.content, fg_color="white", corner_radius=15
        )
        form.pack(fill="x", padx=35, pady=10)

        self.make_label(form, "Add Water Intake", 20, True).pack(
            anchor="w", padx=25, pady=(20, 10)
        )

        self.water_entry = ctk.CTkEntry(
            form, width=250, height=40,
            placeholder_text="Amount in ml (e.g. 250)"
        )
        self.water_entry.pack(anchor="w", padx=25, pady=8)

        ctk.CTkButton(
            form, text="Add Water", width=250,
            command=self.save_water
        ).pack(anchor="w", padx=25, pady=(5, 20))

        self.water_summary = ctk.CTkFrame(
            self.content, fg_color="white", corner_radius=15
        )
        self.water_summary.pack(
            fill="both", expand=True, padx=35, pady=15
        )
        self.refresh_water_summary()

    def save_water(self):
        try:
            amount = int(self.water_entry.get().strip())
            if not 1 <= amount <= 5000:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Invalid Amount",
                "Enter a whole number from 1 to 5000 ml."
            )
            return

        add_water_log(self.current_user["id"], amount)
        self.water_entry.delete(0, "end")
        self.refresh_water_summary()
        messagebox.showinfo("Saved", f"{amount} ml recorded successfully!")

    def refresh_water_summary(self):
        for widget in self.water_summary.winfo_children():
            widget.destroy()

        user_id = self.current_user["id"]
        total = get_today_water_total(user_id)
        logs = get_today_water_logs(user_id)

        self.make_label(
            self.water_summary, "Today's Water Records", 20, True
        ).pack(anchor="w", padx=25, pady=(20, 10))

        self.make_label(
            self.water_summary, f"Total recorded: {total} ml",
            23, True, "#2878B5"
        ).pack(anchor="w", padx=25, pady=10)

        for log in logs:
            self.make_label(
                self.water_summary,
                f"• {log['amount_ml']} ml — {log['logged_at']}", 13
            ).pack(anchor="w", padx=25, pady=4)

        if not logs:
            self.make_label(
                self.water_summary, "No water records added today.",
                13, color="#64748B"
            ).pack(anchor="w", padx=25, pady=10)

    # SLEEP TRACKER
    def show_sleep_tracker(self):
        self.clear_screen()
        self.create_sidebar()
        self.create_content_area()

        self.make_label(
            self.content, "Sleep Tracker", 28, True
        ).pack(anchor="w", padx=35, pady=(30, 15))

        form = ctk.CTkFrame(
            self.content, fg_color="white", corner_radius=15
        )
        form.pack(fill="x", padx=35, pady=10)

        self.make_label(form, "Add Sleep Record", 20, True).pack(
            anchor="w", padx=25, pady=(20, 10)
        )

        fields = ctk.CTkFrame(form, fg_color="transparent")
        fields.pack(anchor="w", padx=25, pady=5)

        self.sleep_hours_entry = ctk.CTkEntry(
            fields, width=120, placeholder_text="Hours"
        )
        self.sleep_hours_entry.pack(side="left", padx=(0, 10))

        self.sleep_minutes_entry = ctk.CTkEntry(
            fields, width=120, placeholder_text="Minutes"
        )
        self.sleep_minutes_entry.pack(side="left")

        ctk.CTkButton(
            form, text="Save Sleep Record",
            command=self.save_sleep
        ).pack(anchor="w", padx=25, pady=20)

        self.sleep_summary = ctk.CTkFrame(
            self.content, fg_color="white", corner_radius=15
        )
        self.sleep_summary.pack(
            fill="both", expand=True, padx=35, pady=15
        )
        self.refresh_sleep_summary()

    def save_sleep(self):
        try:
            hours = int(self.sleep_hours_entry.get() or "0")
            minutes = int(self.sleep_minutes_entry.get() or "0")
            total = hours * 60 + minutes

            if hours < 0 or hours > 24 or minutes < 0 or minutes > 59:
                raise ValueError
            if total <= 0 or total > 1440:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Invalid Duration",
                "Enter valid hours (0–24) and minutes (0–59)."
            )
            return

        add_sleep_log(self.current_user["id"], total)
        self.sleep_hours_entry.delete(0, "end")
        self.sleep_minutes_entry.delete(0, "end")
        self.refresh_sleep_summary()
        messagebox.showinfo("Saved", "Sleep record saved successfully!")

    def refresh_sleep_summary(self):
        for widget in self.sleep_summary.winfo_children():
            widget.destroy()

        today = get_today_sleep_logs(self.current_user["id"])
        history = get_sleep_history(self.current_user["id"])
        total = sum(x["duration_minutes"] for x in today)

        self.make_label(
            self.sleep_summary, "Today's Sleep Records", 20, True
        ).pack(anchor="w", padx=25, pady=(20, 10))

        self.make_label(
            self.sleep_summary,
            self.format_duration(total) if total else "No sleep records today",
            22, True, "#2878B5"
        ).pack(anchor="w", padx=25, pady=8)

        self.make_label(
            self.sleep_summary, "Sleep History (Latest 10)", 15, True
        ).pack(anchor="w", padx=25, pady=(12, 8))

        for log in history:
            self.make_label(
                self.sleep_summary,
                f"• {self.format_duration(log['duration_minutes'])} — {log['logged_at']}",
                13
            ).pack(anchor="w", padx=25, pady=3)

        if not history:
            self.make_label(
                self.sleep_summary, "No sleep history available yet.",
                13, color="#64748B"
            ).pack(anchor="w", padx=25, pady=8)

    # ACTIVITY TRACKER
    def show_activity_tracker(self):
        self.clear_screen()
        self.create_sidebar()
        self.create_content_area()

        self.make_label(
            self.content, "Activity Tracker", 28, True
        ).pack(anchor="w", padx=35, pady=(30, 5))

        self.make_label(
            self.content, "Record your daily physical activities.",
            14, color="#64748B"
        ).pack(anchor="w", padx=35, pady=(0, 20))

        form = ctk.CTkFrame(
            self.content, fg_color="white", corner_radius=15
        )
        form.pack(fill="x", padx=35, pady=10)

        self.make_label(form, "Add Activity", 20, True).pack(
            anchor="w", padx=25, pady=(20, 10)
        )

        self.activity_name_entry = ctk.CTkEntry(
            form, width=300, height=40,
            placeholder_text="Activity (e.g. Walking, Cycling)"
        )
        self.activity_name_entry.pack(anchor="w", padx=25, pady=7)

        self.activity_duration_entry = ctk.CTkEntry(
            form, width=300, height=40,
            placeholder_text="Duration in minutes"
        )
        self.activity_duration_entry.pack(anchor="w", padx=25, pady=7)

        self.activity_notes_entry = ctk.CTkEntry(
            form, width=300, height=40,
            placeholder_text="Notes (optional)"
        )
        self.activity_notes_entry.pack(anchor="w", padx=25, pady=7)

        ctk.CTkButton(
            form, text="Save Activity", width=300,
            command=self.save_activity
        ).pack(anchor="w", padx=25, pady=(10, 20))

        self.activity_summary = ctk.CTkFrame(
            self.content, fg_color="white", corner_radius=15
        )
        self.activity_summary.pack(
            fill="both", expand=True, padx=35, pady=15
        )
        self.refresh_activity_summary()

    def save_activity(self):
        name = self.activity_name_entry.get().strip()
        duration_text = self.activity_duration_entry.get().strip()
        notes = self.activity_notes_entry.get().strip()

        if not name:
            messagebox.showerror("Missing Activity", "Enter an activity name.")
            return

        try:
            duration = int(duration_text)
            if not 1 <= duration <= 1440:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Invalid Duration",
                "Enter a whole number of minutes from 1 to 1440."
            )
            return

        add_activity_log(
            self.current_user["id"], name, duration, notes
        )

        self.activity_name_entry.delete(0, "end")
        self.activity_duration_entry.delete(0, "end")
        self.activity_notes_entry.delete(0, "end")

        self.refresh_activity_summary()
        messagebox.showinfo("Saved", "Activity recorded successfully!")

    def refresh_activity_summary(self):
        for widget in self.activity_summary.winfo_children():
            widget.destroy()

        user_id = self.current_user["id"]
        total = get_today_activity_total(user_id)
        history = get_activity_history(user_id)

        self.make_label(
            self.activity_summary, "Today's Activity", 20, True
        ).pack(anchor="w", padx=25, pady=(20, 8))

        self.make_label(
            self.activity_summary, f"Total recorded: {total} minutes",
            21, True, "#2878B5"
        ).pack(anchor="w", padx=25, pady=8)

        self.make_label(
            self.activity_summary, "Activity History (Latest 20)", 15, True
        ).pack(anchor="w", padx=25, pady=(12, 8))

        if not history:
            self.make_label(
                self.activity_summary, "No activities recorded yet.",
                13, color="#64748B"
            ).pack(anchor="w", padx=25, pady=8)

        for item in history:
            details = (
                f"• {item['activity_name']} — "
                f"{item['duration_minutes']} minutes"
            )
            if item["notes"]:
                details += f" | {item['notes']}"
            details += f" — {item['logged_at']}"

            self.make_label(
                self.activity_summary, details, 12, color="#334155"
            ).pack(anchor="w", padx=25, pady=4)

    # FOOD JOURNAL
    def show_food_journal(self):
        self.clear_screen()
        self.create_sidebar()
        self.create_content_area()

        self.make_label(
            self.content, "Food Journal", 28, True
        ).pack(anchor="w", padx=35, pady=(30, 5))

        self.make_label(
            self.content,
            "Keep a simple record of your meals and food entries.",
            14, color="#64748B"
        ).pack(anchor="w", padx=35, pady=(0, 20))

        form = ctk.CTkFrame(
            self.content, fg_color="white", corner_radius=15
        )
        form.pack(fill="x", padx=35, pady=10)

        self.make_label(form, "Add Food Entry", 20, True).pack(
            anchor="w", padx=25, pady=(20, 10)
        )

        self.food_name_entry = ctk.CTkEntry(
            form, width=320, height=40,
            placeholder_text="Food name (e.g. Idli)"
        )
        self.food_name_entry.pack(anchor="w", padx=25, pady=7)

        self.meal_type_menu = ctk.CTkOptionMenu(
            form, width=320, height=40,
            values=["Breakfast", "Lunch", "Dinner", "Snack"]
        )
        self.meal_type_menu.pack(anchor="w", padx=25, pady=7)

        self.food_notes_entry = ctk.CTkEntry(
            form, width=320, height=40,
            placeholder_text="Notes (optional)"
        )
        self.food_notes_entry.pack(anchor="w", padx=25, pady=7)

        ctk.CTkButton(
            form, text="Save Food Entry", width=320,
            command=self.save_food
        ).pack(anchor="w", padx=25, pady=(10, 20))

        self.food_summary = ctk.CTkFrame(
            self.content, fg_color="white", corner_radius=15
        )
        self.food_summary.pack(
            fill="both", expand=True, padx=35, pady=15
        )

        self.refresh_food_summary()

    def save_food(self):
        food_name = self.food_name_entry.get().strip()
        meal_type = self.meal_type_menu.get()
        notes = self.food_notes_entry.get().strip()

        if not food_name:
            messagebox.showerror(
                "Missing Food Name", "Please enter a food name."
            )
            return

        add_food_log(
            self.current_user["id"], food_name, meal_type, notes
        )

        self.food_name_entry.delete(0, "end")
        self.food_notes_entry.delete(0, "end")

        self.refresh_food_summary()
        messagebox.showinfo("Saved", "Food entry saved successfully!")

    def refresh_food_summary(self):
        for widget in self.food_summary.winfo_children():
            widget.destroy()

        user_id = self.current_user["id"]
        today_logs = get_today_food_logs(user_id)
        history = get_food_history(user_id)

        self.make_label(
            self.food_summary, "Today's Food Entries", 20, True
        ).pack(anchor="w", padx=25, pady=(20, 10))

        self.make_label(
            self.food_summary,
            f"Entries recorded today: {len(today_logs)}",
            17, True, "#2878B5"
        ).pack(anchor="w", padx=25, pady=5)

        self.make_label(
            self.food_summary, "Food History (Latest 30)", 15, True
        ).pack(anchor="w", padx=25, pady=(12, 8))

        if not history:
            self.make_label(
                self.food_summary, "No food entries recorded yet.",
                13, color="#64748B"
            ).pack(anchor="w", padx=25, pady=8)
            return

        for item in history:
            details = (
                f"• {item['meal_type']}: {item['food_name']}"
            )

            if item["notes"]:
                details += f" | {item['notes']}"

            details += f" — {item['logged_at']}"

            self.make_label(
                self.food_summary, details, 12, color="#334155"
            ).pack(anchor="w", padx=25, pady=4)

    # MEDICINE REMINDER
    def show_medicine(self):
        self.clear_screen()
        self.create_sidebar()
        self.create_content_area()

        self.make_label(
            self.content, "Medicine Reminder", 28, True
        ).pack(anchor="w", padx=35, pady=(25, 5))
        self.make_label(
            self.content,
            "Save reminders using the instructions given by your healthcare professional.",
            13, color="#64748B"
        ).pack(anchor="w", padx=35, pady=(0, 12))

        form = ctk.CTkFrame(self.content, fg_color="white", corner_radius=15)
        form.pack(fill="x", padx=35, pady=8)
        self.make_label(form, "Add a Reminder", 19, True).pack(
            anchor="w", padx=20, pady=(15, 8)
        )

        self.medicine_name_entry = ctk.CTkEntry(
            form, width=340, height=38, placeholder_text="Medicine name"
        )
        self.medicine_name_entry.pack(anchor="w", padx=20, pady=5)
        self.medicine_dosage_entry = ctk.CTkEntry(
            form, width=340, height=38,
            placeholder_text="Dosage instructions (optional)"
        )
        self.medicine_dosage_entry.pack(anchor="w", padx=20, pady=5)
        self.medicine_time_entry = ctk.CTkEntry(
            form, width=340, height=38,
            placeholder_text="YYYY-MM-DD HH:MM"
        )
        self.medicine_time_entry.pack(anchor="w", padx=20, pady=5)
        self.medicine_notes_entry = ctk.CTkEntry(
            form, width=340, height=38, placeholder_text="Notes (optional)"
        )
        self.medicine_notes_entry.pack(anchor="w", padx=20, pady=5)
        ctk.CTkButton(
            form, text="Save Reminder", width=340,
            command=self.save_medicine
        ).pack(anchor="w", padx=20, pady=(8, 15))

        self.medicine_summary = ctk.CTkScrollableFrame(
            self.content, fg_color="white", corner_radius=15
        )
        self.medicine_summary.pack(
            fill="both", expand=True, padx=35, pady=10
        )
        self.refresh_medicine_summary()

    def save_medicine(self):
        name = self.medicine_name_entry.get().strip()
        dosage = self.medicine_dosage_entry.get().strip()
        reminder_at = self.medicine_time_entry.get().strip()
        notes = self.medicine_notes_entry.get().strip()

        if not name:
            messagebox.showerror("Missing Name", "Enter a medicine name.")
            return
        try:
            datetime.strptime(reminder_at, "%Y-%m-%d %H:%M")
        except ValueError:
            messagebox.showerror(
                "Invalid Date/Time",
                "Enter date and time as YYYY-MM-DD HH:MM (example: 2026-12-10 18:30)."
            )
            return

        add_medicine_reminder(
            self.current_user["id"], name, dosage, reminder_at, notes
        )
        for entry in (
            self.medicine_name_entry, self.medicine_dosage_entry,
            self.medicine_time_entry, self.medicine_notes_entry
        ):
            entry.delete(0, "end")
        self.refresh_medicine_summary()
        messagebox.showinfo(
            "Saved", "Your reminder has been saved. Keep the app open for its popup."
        )

    def refresh_medicine_summary(self):
        for widget in self.medicine_summary.winfo_children():
            widget.destroy()
        self.make_label(
            self.medicine_summary, "Saved Reminders", 19, True
        ).pack(anchor="w", padx=18, pady=(15, 8))
        history = get_medicine_history(self.current_user["id"])
        if not history:
            self.make_label(
                self.medicine_summary, "No reminders saved yet.",
                13, color="#64748B"
            ).pack(anchor="w", padx=18, pady=8)
            return
        for item in history:
            status = "Reminder delivered" if item["notified"] else "Pending"
            details = f"{item['medicine_name']}  |  {item['reminder_at']}  |  {status}"
            if item["dosage_text"]:
                details += f"\nInstructions: {item['dosage_text']}"
            if item["notes"]:
                details += f"\nNotes: {item['notes']}"
            card = ctk.CTkFrame(self.medicine_summary, fg_color="#F7F7F1")
            card.pack(fill="x", padx=12, pady=5)
            self.make_label(card, details, 12, color="#334155").pack(
                anchor="w", padx=12, pady=9
            )

    def schedule_reminder_check(self):
        if self.reminder_check_id is not None:
            try:
                self.app.after_cancel(self.reminder_check_id)
            except Exception:
                pass
        self.check_medicine_reminders()

    def check_medicine_reminders(self):
        if self.current_user is not None:
            due = get_due_medicine_reminders(self.current_user["id"])
            if due:
                messages = []
                for item in due:
                    mark_medicine_reminder_notified(item["id"])
                    messages.append(
                        f"{item['medicine_name']} — scheduled for {item['reminder_at']}"
                    )
                messagebox.showinfo(
                    "Medicine Reminder",
                    "Reminder time reached:\n\n" + "\n".join(messages) +
                    "\n\nPlease follow the instructions provided by your healthcare professional."
                )
        self.reminder_check_id = self.app.after(15000, self.check_medicine_reminders)

    # HEALTH REPORTS
    def show_health_reports(self):
        self.clear_screen()
        self.create_sidebar()
        self.create_content_area()

        self.make_label(
            self.content, "Health Reports", 28, True
        ).pack(anchor="w", padx=30, pady=(25, 5))
        self.make_label(
            self.content, "A summary of the records you have entered.",
            13, color="#64748B"
        ).pack(anchor="w", padx=30, pady=(0, 12))

        actions = ctk.CTkFrame(self.content, fg_color="transparent")
        actions.pack(fill="x", padx=25, pady=5)
        ctk.CTkButton(
            actions, text="Refresh Report", command=self.show_health_reports
        ).pack(side="left", padx=6)
        ctk.CTkButton(
            actions, text="Export CSV", fg_color="#789477",
            command=self.export_health_report
        ).pack(side="left", padx=6)

        report = ctk.CTkScrollableFrame(
            self.content, fg_color="white", corner_radius=15
        )
        report.pack(fill="both", expand=True, padx=30, pady=10)

        user_id = self.current_user["id"]
        water_total = get_today_water_total(user_id)
        sleep_today = get_today_sleep_logs(user_id)
        sleep_total = sum(row["duration_minutes"] for row in sleep_today)
        activity_total = get_today_activity_total(user_id)
        food_today = get_today_food_logs(user_id)
        medicine_history = get_medicine_history(user_id)
        activity_history = get_activity_history(user_id)
        sleep_history = get_sleep_history(user_id)

        summary_items = [
            ("Water recorded today", f"{water_total} ml"),
            ("Sleep recorded today", self.format_duration(sleep_total) if sleep_total else "No entry"),
            ("Activity recorded today", f"{activity_total} minutes"),
            ("Food entries today", str(len(food_today))),
            ("Medicine reminders saved", str(len(medicine_history)))
        ]
        self.make_label(report, "Overview", 20, True).pack(
            anchor="w", padx=20, pady=(15, 8)
        )
        for title, value in summary_items:
            line = ctk.CTkFrame(report, fg_color="#F7F7F1", corner_radius=9)
            line.pack(fill="x", padx=15, pady=4)
            self.make_label(line, title, 13).pack(side="left", padx=12, pady=10)
            self.make_label(line, value, 13, True, "#2878B5").pack(
                side="right", padx=12, pady=10
            )

        self.make_label(report, "Recent Activity", 18, True).pack(
            anchor="w", padx=20, pady=(18, 6)
        )
        if not activity_history:
            self.make_label(report, "No activity records yet.", 12, color="#64748B").pack(
                anchor="w", padx=20, pady=3
            )
        for item in activity_history[:5]:
            self.make_label(
                report,
                f"• {item['activity_name']} — {item['duration_minutes']} min — {item['logged_at']}",
                12, color="#334155"
            ).pack(anchor="w", padx=20, pady=3)

        self.make_label(report, "Recent Sleep Records", 18, True).pack(
            anchor="w", padx=20, pady=(15, 6)
        )
        if not sleep_history:
            self.make_label(report, "No sleep records yet.", 12, color="#64748B").pack(
                anchor="w", padx=20, pady=3
            )
        for item in sleep_history[:5]:
            self.make_label(
                report,
                f"• {self.format_duration(item['duration_minutes'])} — {item['logged_at']}",
                12, color="#334155"
            ).pack(anchor="w", padx=20, pady=3)

        self.make_label(report, "Food Entries Today", 18, True).pack(
            anchor="w", padx=20, pady=(15, 6)
        )
        if not food_today:
            self.make_label(report, "No food entries today.", 12, color="#64748B").pack(
                anchor="w", padx=20, pady=3
            )
        for item in food_today:
            self.make_label(
                report, f"• {item['meal_type']}: {item['food_name']}",
                12, color="#334155"
            ).pack(anchor="w", padx=20, pady=3)

    def export_health_report(self):
        path = filedialog.asksaveasfilename(
            title="Save Health Report",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile="health_report.csv"
        )
        if not path:
            return
        user_id = self.current_user["id"]
        rows = []
        for item in get_activity_history(user_id):
            rows.append(["Activity", item["activity_name"],
                         item["duration_minutes"], item["logged_at"], item["notes"] or ""])
        for item in get_sleep_history(user_id):
            rows.append(["Sleep", "Sleep record", item["duration_minutes"], item["logged_at"], ""])
        for item in get_food_history(user_id):
            rows.append(["Food", item["food_name"], item["meal_type"], item["logged_at"], item["notes"] or ""])
        for item in get_medicine_history(user_id):
            rows.append(["Medicine reminder", item["medicine_name"],
                         item["dosage_text"] or "", item["reminder_at"], item["notes"] or ""])
        rows.append(["Steps", "Daily step count", self.get_today_steps(),
                     datetime.now().strftime("%Y-%m-%d"), "Manually entered"])
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as file:
                writer = csv.writer(file)
                writer.writerow(["Record Type", "Name", "Value / Details", "Date / Time", "Notes"])
                writer.writerows(rows)
            messagebox.showinfo("Export Complete", "Your report was exported successfully.")
        except OSError as error:
            messagebox.showerror("Export Failed", str(error))

    # OTHER SECTIONS
    def coming_soon(self):
        messagebox.showinfo(
            "Coming Soon",
            "This section will be added in a future update."
        )

    def logout(self):
        self.current_user = None
        self.reminder_check_id = None
        self.show_login()


if __name__ == "__main__":
    app = ctk.CTk()
    HealthManager(app)
    app.mainloop()
