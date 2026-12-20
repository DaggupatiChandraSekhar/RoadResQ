import sqlite3
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Vercel uses temporary storage.
if os.getenv("VERCEL"):
    DATABASE_DIR = Path("/tmp")
else:
    DATABASE_DIR = BASE_DIR / "database"

DATABASE_PATH = DATABASE_DIR / "roadresq.db"


def get_db_connection():
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():
    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sensor_id TEXT NOT NULL,
            severity TEXT NOT NULL,
            latitude REAL,
            longitude REAL,
            impact_force REAL,
            vehicle_speed REAL,
            timestamp TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            reason TEXT,
            indicators_detected TEXT,
            sensor_summary TEXT
        )
    """)

    existing_columns = [
        row["name"] for row in
        connection.execute("PRAGMA table_info(incidents)").fetchall()
    ]

    new_columns = {
        "reason": "TEXT",
        "indicators_detected": "TEXT",
        "sensor_summary": "TEXT"
    }

    for column, data_type in new_columns.items():
        if column not in existing_columns:
            connection.execute(
                f"ALTER TABLE incidents ADD COLUMN {column} {data_type}"
            )

    connection.commit()
    connection.close()

    print("RoadResQ database initialized successfully!")


if __name__ == "__main__":
    initialize_database()