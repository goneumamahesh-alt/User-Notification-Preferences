"""
database.py
------------
Handles the SQLite database connection and initial table creation
for the User Notification Preferences API.
"""

import sqlite3
import os

# Name of the SQLite database file (created automatically if missing)
DATABASE_NAME = "notifications.db"


def get_db_connection():
    """
    Opens a new database connection.
    - Uses sqlite3.Row so rows can be accessed like dictionaries (row["column"]).
    Returns:
        sqlite3.Connection object
    """
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """
    Creates the 'notification_preferences' table if it does not already exist.
    This function is safe to call every time the app starts.
    """
    # If the DB file doesn't exist yet, sqlite3.connect() will create it automatically.
    db_exists = os.path.exists(DATABASE_NAME)

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notification_preferences (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL UNIQUE,
            email BOOLEAN NOT NULL DEFAULT 0,
            sms BOOLEAN NOT NULL DEFAULT 0,
            push BOOLEAN NOT NULL DEFAULT 0,
            events TEXT NOT NULL DEFAULT '[]'
        )
    """)

    conn.commit()
    conn.close()

    if not db_exists:
        print(f"[database.py] New SQLite database created: {DATABASE_NAME}")
    else:
        print(f"[database.py] Using existing SQLite database: {DATABASE_NAME}")
