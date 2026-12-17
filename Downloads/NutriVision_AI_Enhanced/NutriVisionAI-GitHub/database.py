import sqlite3
import json
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).parent / "nutrivision.db"

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS meals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            meal_date TEXT NOT NULL,
            meal_type TEXT NOT NULL,
            items_json TEXT NOT NULL,
            total_calories REAL NOT NULL DEFAULT 0,
            notes TEXT,
            created_at TEXT NOT NULL
        )""")
        conn.execute("""
        CREATE TABLE IF NOT EXISTS water_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            log_date TEXT NOT NULL,
            amount_ml INTEGER NOT NULL,
            created_at TEXT NOT NULL
        )""")
        conn.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            setting_key TEXT PRIMARY KEY,
            setting_value TEXT NOT NULL
        )""")
        defaults = {
            "calorie_goal": "2000",
            "protein_goal": "60",
            "carbs_goal": "250",
            "fat_goal": "65",
            "water_goal": "2000"
        }
        for key, value in defaults.items():
            conn.execute("INSERT OR IGNORE INTO settings(setting_key, setting_value) VALUES (?, ?)", (key, value))
        conn.commit()

def add_meal(meal_date, meal_type, items, notes=""):
    calories = sum(float(x.get("calories", 0)) for x in items)
    with connect() as conn:
        conn.execute(
            "INSERT INTO meals (meal_date, meal_type, items_json, total_calories, notes, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (meal_date, meal_type, json.dumps(items), calories, notes, datetime.now().strftime("%H:%M"))
        )
        conn.commit()

def get_meals(start_date, end_date):
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM meals WHERE meal_date BETWEEN ? AND ? ORDER BY meal_date DESC, id DESC",
            (start_date, end_date)
        ).fetchall()
    result = []
    for row in rows:
        item = dict(row)
        item["items"] = json.loads(item.pop("items_json"))
        result.append(item)
    return result

def delete_meal(meal_id):
    with connect() as conn:
        conn.execute("DELETE FROM meals WHERE id = ?", (meal_id,))
        conn.commit()

def add_water(log_date, amount_ml):
    with connect() as conn:
        conn.execute(
            "INSERT INTO water_log(log_date, amount_ml, created_at) VALUES (?, ?, ?)",
            (log_date, int(amount_ml), datetime.now().strftime("%H:%M"))
        )
        conn.commit()

def get_water_total(log_date):
    with connect() as conn:
        row = conn.execute("SELECT COALESCE(SUM(amount_ml), 0) AS total FROM water_log WHERE log_date = ?", (log_date,)).fetchone()
        return int(row["total"])

def get_water_entries(log_date):
    with connect() as conn:
        rows = conn.execute("SELECT * FROM water_log WHERE log_date = ? ORDER BY id DESC", (log_date,)).fetchall()
        return [dict(r) for r in rows]

def delete_water(entry_id):
    with connect() as conn:
        conn.execute("DELETE FROM water_log WHERE id = ?", (entry_id,))
        conn.commit()

def get_settings():
    with connect() as conn:
        rows = conn.execute("SELECT setting_key, setting_value FROM settings").fetchall()
        return {r["setting_key"]: float(r["setting_value"]) for r in rows}

def save_settings(values):
    with connect() as conn:
        for key, value in values.items():
            conn.execute(
                "INSERT INTO settings(setting_key, setting_value) VALUES (?, ?) ON CONFLICT(setting_key) DO UPDATE SET setting_value=excluded.setting_value",
                (key, str(value))
            )
        conn.commit()
