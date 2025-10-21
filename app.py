from flask import Flask, request, jsonify
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)

# ✅ Initialize SQLite database
def init_db():
    conn = sqlite3.connect('scores.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS scores (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        device TEXT,
        left_score INTEGER,
        right_score INTEGER,
        timestamp TEXT
    )''')
    conn.commit()
    conn.close()

# ✅ This matches your Android app’s POST to "/"
@app.route('/', methods=['POST'])
def receive_score():
    data = request.get_json()
    print("📥 Received from Android:", data)

    # Basic validation
    if not data or 'device' not in data:
        return jsonify({"status": "error", "message": "Invalid JSON"}), 400

    # Save to database
    conn = sqlite3.connect('scores.db')
    c = conn.cursor()
    c.execute("INSERT INTO scores (device, left_score, right_score, timestamp) VALUES (?, ?, ?, ?)",
              (data['device'], data.get('left', 0), data.get('right', 0),
               datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()

    return jsonify({"status": "success", "data": data})

# ✅ Keep your existing API for optional manual testing
@app.route('/update_score', methods=['POST'])
def update_score():
    data = request.get_json()
    conn = sqlite3.connect('scores.db')
    c = conn.cursor()
    c.execute("INSERT INTO scores (device, left_score, right_score, timestamp) VALUES (?, ?, ?, ?)",
              (data['device'], data['left'], data['right'], datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()
    return {"status": "success"}

# ✅ Endpoint to see all scores
@app.route('/get_scores', methods=['GET'])
def get_scores():
    conn = sqlite3.connect('scores.db')
    c = conn.cursor()
    c.execute("SELECT device, left_score, right_score, timestamp FROM scores ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    return jsonify(rows)

# ✅ Main entry point (Render requirement)
if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", 10000))  # Render provides the PORT variable
    app.run(host="0.0.0.0", port=port)

