"""
app.py
------
Main Flask application for the User Notification Preferences API.

Endpoints:
    POST   /preferences            -> create a new preference record
    GET    /preferences/<user_id>  -> fetch a user's preferences
    PUT    /preferences/<user_id>  -> update a user's preferences
    DELETE /preferences/<user_id>  -> delete a user's preferences

Run with:
    python app.py
"""

from flask import Flask, request, jsonify
from database import init_db
import models

app = Flask(__name__)


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------

def validate_boolean_field(value, field_name, errors):
    """Adds an error message to `errors` if value is provided but not a boolean."""
    if value is not None and not isinstance(value, bool):
        errors.append(f"'{field_name}' must be a boolean (true/false).")


def validate_events_field(value, errors, required=False):
    """
    Validates that 'events' is a list of strings.
    If required=True, the field must be present.
    """
    if value is None:
        if required:
            errors.append("'events' is required and must be an array of strings.")
        return

    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        errors.append("'events' must be an array of strings, e.g. [\"booked\", \"reminder\"].")


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/preferences", methods=["POST"])
def create_preference():
    """
    Create a new notification preference record.

    Expected JSON body:
    {
        "user_id": "u42",
        "email": true,
        "sms": false,
        "push": true,
        "events": ["booked", "reminder"]
    }
    """
    data = request.get_json(silent=True)

    if data is None:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    errors = []

    # user_id is required and must be a non-empty string
    user_id = data.get("user_id")
    if not user_id or not isinstance(user_id, str):
        errors.append("'user_id' is required and must be a string.")

    email = data.get("email", False)
    sms = data.get("sms", False)
    push = data.get("push", False)
    events = data.get("events", [])

    validate_boolean_field(email, "email", errors)
    validate_boolean_field(sms, "sms", errors)
    validate_boolean_field(push, "push", errors)
    validate_events_field(events, errors, required=False)

    if errors:
        return jsonify({"error": "Validation failed", "details": errors}), 400

    result = models.create_preference(
        user_id=user_id,
        email=bool(email),
        sms=bool(sms),
        push=bool(push),
        events=events
    )

    if result is None:
        return jsonify({
            "error": f"Preferences for user_id '{user_id}' already exist. Use PUT to update."
        }), 400

    return jsonify(result), 201


@app.route("/preferences/<user_id>", methods=["GET"])
def get_preference(user_id):
    """Fetch notification preferences for a given user_id."""
    result = models.get_preference(user_id)

    if result is None:
        return jsonify({"error": f"No preferences found for user_id '{user_id}'."}), 404

    return jsonify(result), 200


@app.route("/preferences/<user_id>", methods=["PUT"])
def update_preference(user_id):
    """
    Update one or more fields (email, sms, push, events) for a user.

    Expected JSON body (any subset of fields):
    {
        "email": false,
        "events": ["cancelled"]
    }
    """
    data = request.get_json(silent=True)

    if data is None:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    errors = []

    email = data.get("email")
    sms = data.get("sms")
    push = data.get("push")
    events = data.get("events")

    validate_boolean_field(email, "email", errors)
    validate_boolean_field(sms, "sms", errors)
    validate_boolean_field(push, "push", errors)
    validate_events_field(events, errors, required=False)

    if errors:
        return jsonify({"error": "Validation failed", "details": errors}), 400

    # If no fields were provided at all, treat it as a bad request
    if all(v is None for v in [email, sms, push, events]):
        return jsonify({
            "error": "At least one field (email, sms, push, events) must be provided."
        }), 400

    result = models.update_preference(
        user_id=user_id,
        email=email,
        sms=sms,
        push=push,
        events=events
    )

    if result is None:
        return jsonify({"error": f"No preferences found for user_id '{user_id}'."}), 404

    return jsonify(result), 200


@app.route("/preferences/<user_id>", methods=["DELETE"])
def delete_preference(user_id):
    """Delete notification preferences for a given user_id."""
    deleted = models.delete_preference(user_id)

    if not deleted:
        return jsonify({"error": f"No preferences found for user_id '{user_id}'."}), 404

    return jsonify({"message": f"Preferences for user_id '{user_id}' deleted successfully."}), 200


# ---------------------------------------------------------------------------
# Error handlers (fallbacks for unmatched routes / methods)
# ---------------------------------------------------------------------------

@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Resource not found."}), 404


@app.errorhandler(405)
def method_not_allowed(e):
    return jsonify({"error": "Method not allowed on this endpoint."}), 405


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Automatically creates the SQLite DB and table if they don't exist
    init_db()
    app.run(debug=True, host="0.0.0.0", port=5000)
