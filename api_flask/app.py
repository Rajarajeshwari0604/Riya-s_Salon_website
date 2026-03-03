from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
from datetime import datetime

app = Flask(__name__)
CORS(app)

DB = "database.db"

def init_db():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT,
            service TEXT NOT NULL,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            notes TEXT,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "message": "Flask API running ✅"})

@app.route("/api/bookings", methods=["POST"])
def create_booking():
    data = request.get_json(force=True)

    required = ["name", "phone", "service", "date", "time"]
    for k in required:
        if not data.get(k):
            return jsonify({"message": f"Missing field: {k}"}), 400

    name = data["name"].strip()
    phone = data["phone"].strip()
    email = (data.get("email") or "").strip()
    service = data["service"].strip()
    date = data["date"].strip()
    time = data["time"].strip()
    notes = (data.get("notes") or "").strip()
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO bookings (name, phone, email, service, date, time, notes, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (name, phone, email, service, date, time, notes, created_at))
    conn.commit()
    booking_id = cur.lastrowid
    conn.close()

    return jsonify({"message": "Booking created", "booking_id": booking_id}), 201

@app.route("/api/bookings", methods=["GET"])
def list_bookings():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT * FROM bookings ORDER BY id DESC")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return jsonify(rows)

@app.route("/api/bookings/<int:booking_id>", methods=["GET"])
def get_booking(booking_id):
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT * FROM bookings WHERE id=?", (booking_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return jsonify({"message": "Not found"}), 404
    return jsonify(dict(row))

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)