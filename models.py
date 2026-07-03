"""
models.py
---------
Contains the data-access logic (CRUD operations) for notification
preferences. Keeps database queries separate from Flask route handlers.
"""

import json
from database import get_db_connection


def row_to_dict(row):
    """
    Converts a sqlite3.Row into a plain Python dictionary,
    decoding the 'events' JSON string back into a list.
    """
    if row is None:
        return None

    return {
        "user_id": row["user_id"],
        "email": bool(row["email"]),
        "sms": bool(row["sms"]),
        "push": bool(row["push"]),
        "events": json.loads(row["events"])
    }


def create_preference(user_id, email, sms, push, events):
    """
    Inserts a new notification preference record.
    Returns the created record as a dictionary, or None if user_id already exists.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check for existing user_id to avoid duplicates
    existing = cursor.execute(
        "SELECT * FROM notification_preferences WHERE user_id = ?", (user_id,)
    ).fetchone()

    if existing:
        conn.close()
        return None  # Signal to the route that this user already has preferences

    cursor.execute(
        """
        INSERT INTO notification_preferences (user_id, email, sms, push, events)
        VALUES (?, ?, ?, ?, ?)
        """,
        (user_id, int(email), int(sms), int(push), json.dumps(events))
    )
    conn.commit()

    new_row = cursor.execute(
        "SELECT * FROM notification_preferences WHERE user_id = ?", (user_id,)
    ).fetchone()
    conn.close()

    return row_to_dict(new_row)


def get_preference(user_id):
    """
    Retrieves the notification preference for a given user_id.
    Returns a dictionary, or None if not found.
    """
    conn = get_db_connection()
    row = conn.execute(
        "SELECT * FROM notification_preferences WHERE user_id = ?", (user_id,)
    ).fetchone()
    conn.close()

    return row_to_dict(row)


def update_preference(user_id, email=None, sms=None, push=None, events=None):
    """
    Updates only the fields that are provided (partial update).
    Returns the updated record as a dictionary, or None if the user was not found.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    existing = cursor.execute(
        "SELECT * FROM notification_preferences WHERE user_id = ?", (user_id,)
    ).fetchone()

    if existing is None:
        conn.close()
        return None

    # Use existing values as fallback when a field isn't provided in the request
    new_email = int(email) if email is not None else existing["email"]
    new_sms = int(sms) if sms is not None else existing["sms"]
    new_push = int(push) if push is not None else existing["push"]
    new_events = json.dumps(events) if events is not None else existing["events"]

    cursor.execute(
        """
        UPDATE notification_preferences
        SET email = ?, sms = ?, push = ?, events = ?
        WHERE user_id = ?
        """,
        (new_email, new_sms, new_push, new_events, user_id)
    )
    conn.commit()

    updated_row = cursor.execute(
        "SELECT * FROM notification_preferences WHERE user_id = ?", (user_id,)
    ).fetchone()
    conn.close()

    return row_to_dict(updated_row)


def delete_preference(user_id):
    """
    Deletes the notification preference record for the given user_id.
    Returns True if a record was deleted, False if the user was not found.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    existing = cursor.execute(
        "SELECT * FROM notification_preferences WHERE user_id = ?", (user_id,)
    ).fetchone()

    if existing is None:
        conn.close()
        return False

    cursor.execute(
        "DELETE FROM notification_preferences WHERE user_id = ?", (user_id,)
    )
    conn.commit()
    conn.close()

    return True
