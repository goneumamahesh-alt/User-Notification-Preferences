# User Notification Preferences API

A simple REST API built with **Flask** and **SQLite** that lets users opt in or
opt out of notification channels (**email**, **SMS**, **push**) for different
event types (e.g. `booked`, `reminder`, `cancelled`).

---

## Project Structure

```
notification-preferences/
│── app.py              # Flask app: routes, validation, request/response handling
│── models.py            # Database access logic (CRUD operations)
│── database.py           # SQLite connection + table creation
│── requirements.txt       # Python dependencies
│── README.md            # This file
```

---

## Requirements

- Python 3.8+
- pip

---

## Setup & Run

1. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

2. **Run the app**

   ```bash
   python app.py
   ```

   The server starts at `http://127.0.0.1:5000`.

   The SQLite database file (`notifications.db`) and the
   `notification_preferences` table are **created automatically** on first
   run — no manual setup needed.

---

## Database Schema

Table: `notification_preferences`

| Column   | Type    | Notes                                  |
|----------|---------|-----------------------------------------|
| id       | INTEGER | Primary key, auto-increment             |
| user_id  | TEXT    | Unique identifier for the user          |
| email    | BOOLEAN | Opt-in status for email notifications   |
| sms      | BOOLEAN | Opt-in status for SMS notifications     |
| push     | BOOLEAN | Opt-in status for push notifications    |
| events   | TEXT    | JSON-encoded array of event type strings|

---

## API Reference

### 1. Create Preferences

`POST /preferences`

**Request body:**

```json
{
  "user_id": "u42",
  "email": true,
  "sms": false,
  "push": true,
  "events": ["booked", "reminder"]
}
```

**Success response — `201 Created`**

```json
{
  "user_id": "u42",
  "email": true,
  "sms": false,
  "push": true,
  "events": ["booked", "reminder"]
}
```

**Error — `400 Bad Request`** (missing/invalid fields)

```json
{
  "error": "Validation failed",
  "details": ["'user_id' is required and must be a string."]
}
```

**Error — `400 Bad Request`** (duplicate user)

```json
{
  "error": "Preferences for user_id 'u42' already exist. Use PUT to update."
}
```

---

### 2. Get Preferences

`GET /preferences/<user_id>`

**Success response — `200 OK`**

```json
{
  "user_id": "u42",
  "email": true,
  "sms": false,
  "push": true,
  "events": ["booked", "reminder"]
}
```

**Error — `404 Not Found`**

```json
{
  "error": "No preferences found for user_id 'u42'."
}
```

---

### 3. Update Preferences

`PUT /preferences/<user_id>`

Send only the fields you want to change (partial update supported).

**Request body:**

```json
{
  "email": false,
  "events": ["cancelled"]
}
```

**Success response — `200 OK`**

```json
{
  "user_id": "u42",
  "email": false,
  "sms": false,
  "push": true,
  "events": ["cancelled"]
}
```

**Error — `400 Bad Request`** (invalid types)

```json
{
  "error": "Validation failed",
  "details": ["'email' must be a boolean (true/false)."]
}
```

**Error — `404 Not Found`**

```json
{
  "error": "No preferences found for user_id 'u42'."
}
```

---

### 4. Delete Preferences

`DELETE /preferences/<user_id>`

**Success response — `200 OK`**

```json
{
  "message": "Preferences for user_id 'u42' deleted successfully."
}
```

**Error — `404 Not Found`**

```json
{
  "error": "No preferences found for user_id 'u42'."
}
```

---

## Sample cURL Requests

```bash
# Create
curl -X POST http://127.0.0.1:5000/preferences \
  -H "Content-Type: application/json" \
  -d '{"user_id":"u42","email":true,"sms":false,"push":true,"events":["booked","reminder"]}'

# Get
curl http://127.0.0.1:5000/preferences/u42

# Update
curl -X PUT http://127.0.0.1:5000/preferences/u42 \
  -H "Content-Type: application/json" \
  -d '{"email":false,"events":["cancelled"]}'

# Delete
curl -X DELETE http://127.0.0.1:5000/preferences/u42
```

---

## Validation Rules

- `user_id` — required, must be a non-empty string.
- `email`, `sms`, `push` — optional, must be booleans (`true`/`false`) if provided.
- `events` — optional, must be an array of strings if provided (e.g. `["booked", "reminder"]`).

---

## HTTP Status Codes Used

| Code | Meaning                                  |
|------|-------------------------------------------|
| 200  | OK — request succeeded (GET/PUT/DELETE)   |
| 201  | Created — new preference record created   |
| 400  | Bad Request — validation failed            |
| 404  | Not Found — user preferences don't exist  |

---

## Notes

- This uses Flask's built-in development server, which is fine for local
  testing but **not** recommended for production. For production, use a WSGI
  server such as Gunicorn or uWSGI behind a reverse proxy.
- The `events` field is stored as a JSON-encoded string in SQLite and is
  automatically converted to/from a Python list in the API responses.
