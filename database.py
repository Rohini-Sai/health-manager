import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATABASE_DIR = BASE_DIR / "database"
DATABASE_DIR.mkdir(exist_ok=True)
DATABASE_PATH = DATABASE_DIR / "health.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


@contextmanager
def open_connection():
    connection = get_connection()
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database():
    with open_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS health_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                record_type TEXT NOT NULL,
                record_value TEXT NOT NULL,
                recorded_on DATE NOT NULL,
                notes TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS water_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                amount_ml INTEGER NOT NULL,
                logged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS sleep_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                duration_minutes INTEGER NOT NULL,
                logged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS activity_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                activity_name TEXT NOT NULL,
                duration_minutes INTEGER NOT NULL,
                notes TEXT,
                logged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS food_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                food_name TEXT NOT NULL,
                meal_type TEXT NOT NULL,
                notes TEXT,
                logged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS medicine_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                medicine_name TEXT NOT NULL,
                dosage_text TEXT,
                reminder_at TEXT NOT NULL,
                notes TEXT,
                notified INTEGER DEFAULT 0,
                logged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS step_logs (
                user_id INTEGER NOT NULL,
                step_date TEXT NOT NULL,
                steps INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (user_id, step_date),
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
    print("Database initialized successfully!")


# WATER TRACKER
def add_water_log(user_id, amount_ml):
    with open_connection() as connection:
        connection.execute(
            "INSERT INTO water_logs (user_id, amount_ml) VALUES (?, ?)",
            (user_id, amount_ml)
        )


def get_today_water_total(user_id):
    with open_connection() as connection:
        result = connection.execute("""
            SELECT COALESCE(SUM(amount_ml), 0) AS total
            FROM water_logs WHERE user_id = ?
            AND DATE(logged_at, 'localtime') = DATE('now', 'localtime')
        """, (user_id,)).fetchone()
    return result["total"]


def get_today_water_logs(user_id):
    with open_connection() as connection:
        return connection.execute("""
            SELECT amount_ml, logged_at FROM water_logs
            WHERE user_id = ?
            AND DATE(logged_at, 'localtime') = DATE('now', 'localtime')
            ORDER BY logged_at DESC
        """, (user_id,)).fetchall()


# SLEEP TRACKER
def add_sleep_log(user_id, duration_minutes):
    with open_connection() as connection:
        connection.execute(
            "INSERT INTO sleep_logs (user_id, duration_minutes) VALUES (?, ?)",
            (user_id, duration_minutes)
        )


def get_today_sleep_logs(user_id):
    with open_connection() as connection:
        return connection.execute("""
            SELECT duration_minutes, logged_at FROM sleep_logs
            WHERE user_id = ?
            AND DATE(logged_at, 'localtime') = DATE('now', 'localtime')
            ORDER BY logged_at DESC
        """, (user_id,)).fetchall()


def get_sleep_history(user_id):
    with open_connection() as connection:
        return connection.execute("""
            SELECT duration_minutes, logged_at FROM sleep_logs
            WHERE user_id = ? ORDER BY logged_at DESC LIMIT 10
        """, (user_id,)).fetchall()


# ACTIVITY TRACKER
def add_activity_log(user_id, activity_name, duration_minutes, notes=""):
    with open_connection() as connection:
        connection.execute("""
            INSERT INTO activity_logs
            (user_id, activity_name, duration_minutes, notes)
            VALUES (?, ?, ?, ?)
        """, (user_id, activity_name, duration_minutes, notes))


def get_activity_history(user_id):
    with open_connection() as connection:
        return connection.execute("""
            SELECT activity_name, duration_minutes, notes, logged_at
            FROM activity_logs WHERE user_id = ?
            ORDER BY logged_at DESC LIMIT 20
        """, (user_id,)).fetchall()


def get_today_activity_total(user_id):
    with open_connection() as connection:
        result = connection.execute("""
            SELECT COALESCE(SUM(duration_minutes), 0) AS total
            FROM activity_logs WHERE user_id = ?
            AND DATE(logged_at, 'localtime') = DATE('now', 'localtime')
        """, (user_id,)).fetchone()
    return result["total"]


# FOOD JOURNAL
def add_food_log(user_id, food_name, meal_type, notes=""):
    with open_connection() as connection:
        connection.execute("""
            INSERT INTO food_logs (user_id, food_name, meal_type, notes)
            VALUES (?, ?, ?, ?)
        """, (user_id, food_name, meal_type, notes))


def get_food_history(user_id):
    with open_connection() as connection:
        return connection.execute("""
            SELECT food_name, meal_type, notes, logged_at
            FROM food_logs WHERE user_id = ?
            ORDER BY logged_at DESC LIMIT 30
        """, (user_id,)).fetchall()


def get_today_food_logs(user_id):
    with open_connection() as connection:
        return connection.execute("""
            SELECT food_name, meal_type, notes, logged_at
            FROM food_logs WHERE user_id = ?
            AND DATE(logged_at, 'localtime') = DATE('now', 'localtime')
            ORDER BY logged_at DESC
        """, (user_id,)).fetchall()


# MEDICINE REMINDERS
def add_medicine_reminder(user_id, medicine_name, dosage_text, reminder_at, notes=""):
    with open_connection() as connection:
        connection.execute("""
            INSERT INTO medicine_logs
            (user_id, medicine_name, dosage_text, reminder_at, notes)
            VALUES (?, ?, ?, ?, ?)
        """, (user_id, medicine_name, dosage_text, reminder_at, notes))


def get_medicine_history(user_id):
    with open_connection() as connection:
        return connection.execute("""
            SELECT id, medicine_name, dosage_text, reminder_at, notes, notified
            FROM medicine_logs WHERE user_id = ?
            ORDER BY reminder_at DESC LIMIT 50
        """, (user_id,)).fetchall()


def get_due_medicine_reminders(user_id):
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M")
    with open_connection() as connection:
        return connection.execute("""
            SELECT id, medicine_name, dosage_text, reminder_at
            FROM medicine_logs
            WHERE user_id = ? AND reminder_at <= ? AND notified = 0
            ORDER BY reminder_at
        """, (user_id, current_time)).fetchall()


def mark_medicine_reminder_notified(reminder_id):
    with open_connection() as connection:
        connection.execute(
            "UPDATE medicine_logs SET notified = 1 WHERE id = ?",
            (reminder_id,)
        )


# STEP COUNTER
def get_today_steps(user_id):
    today = datetime.now().strftime("%Y-%m-%d")
    with open_connection() as connection:
        row = connection.execute(
            "SELECT steps FROM step_logs WHERE user_id = ? AND step_date = ?",
            (user_id, today)
        ).fetchone()
    return row["steps"] if row else 0


def get_last_seven_days_steps(user_id):
    today = datetime.now().date()
    start_date = (today - timedelta(days=6)).strftime("%Y-%m-%d")
    with open_connection() as connection:
        rows = connection.execute(
            "SELECT step_date, steps FROM step_logs WHERE user_id = ? AND step_date >= ?",
            (user_id, start_date)
        ).fetchall()
    totals = {row["step_date"]: row["steps"] for row in rows}
    return [
        (
            (today - timedelta(days=offset)).strftime("%a"),
            totals.get((today - timedelta(days=offset)).strftime("%Y-%m-%d"), 0)
        )
        for offset in range(6, -1, -1)
    ]


def add_steps(user_id, amount):
    today = datetime.now().strftime("%Y-%m-%d")
    with open_connection() as connection:
        connection.execute("""
            INSERT INTO step_logs (user_id, step_date, steps)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id, step_date)
            DO UPDATE SET steps = steps + excluded.steps
        """, (user_id, today, amount))


def reset_today_steps(user_id):
    today = datetime.now().strftime("%Y-%m-%d")
    with open_connection() as connection:
        connection.execute(
            "UPDATE step_logs SET steps = 0 WHERE user_id = ? AND step_date = ?",
            (user_id, today)
        )


if __name__ == "__main__":
    initialize_database()
