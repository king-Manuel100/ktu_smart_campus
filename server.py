"""KTU Smart Campus local Flask + SQLite backend."""
from pathlib import Path
import hmac
import os
import secrets
import sqlite3
from flask import Flask, jsonify, request

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "ktu_smart_campus.db"
app = Flask(__name__, static_folder=str(BASE_DIR / "static"), static_url_path="")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD") or secrets.token_urlsafe(8)

@app.before_request
def require_admin():
    changes_data = request.method not in ("GET", "HEAD", "OPTIONS")
    if not (changes_data or request.path == "/admin.html"):
        return None
    auth = request.authorization
    if auth and auth.username == "admin" and hmac.compare_digest((auth.password or "").encode(), ADMIN_PASSWORD.encode()):
        return None
    return jsonify(error="Admin login required."), 401, {"WWW-Authenticate": 'Basic realm="KTU admin"'}

def read_coords(data):
    lat, lng = (str(data.get(k) if data.get(k) is not None else "").strip() for k in ("latitude", "longitude"))
    if not lat and not lng:
        return None, None
    lat, lng = float(lat), float(lng)
    if not (-90 <= lat <= 90 and -180 <= lng <= 180):
        raise ValueError
    return lat, lng

SEED_PLACES = [
    ("clinic", "KTU Clinic (Old Administration Block)", "Health", "✚", "University clinic. Building entrance pin requires field verification."),
    ("ccb", "Central Classroom Block (CCB)", "Academic", "▤", "Central teaching facility. Building entrance pin requires field verification."),
    ("fbms", "FBMS Theatre", "Academic", "▣", "Faculty teaching venue. Building entrance pin requires field verification."),
    ("cafeteria", "SRC Cafeteria", "Food", "☕", "Student cafeteria. Building entrance pin requires field verification."),
    ("hostel", "GETFund Hostel", "Accommodation", "⌂", "University hostel. Building entrance pin requires field verification."),
]

def connect_db():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    with connect_db() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS places (
            id TEXT PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL,
            icon TEXT NOT NULL DEFAULT '⌖', description TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")
        columns = {row["name"] for row in db.execute("PRAGMA table_info(places)")}
        for column in ("latitude", "longitude"):
            if column not in columns:
                db.execute(f"ALTER TABLE places ADD COLUMN {column} REAL")
        if db.execute("SELECT COUNT(*) FROM places").fetchone()[0] == 0:
            db.executemany("INSERT INTO places (id,name,category,icon,description) VALUES (?,?,?,?,?)", SEED_PLACES)

def row_to_dict(row):
    return dict(row)

@app.get("/")
def home():
    return app.send_static_file("index.html")

@app.get("/admin")
def admin_portal():
    return app.send_static_file("admin.html")

@app.get("/api/places")
def get_places():
    with connect_db() as db:
        rows = db.execute("SELECT id,name,category,icon,description,latitude,longitude FROM places ORDER BY name COLLATE NOCASE").fetchall()
    return jsonify([row_to_dict(r) for r in rows])

@app.post("/api/places")
def add_place():
    data = request.get_json(silent=True) or {}
    name, category = str(data.get("name", "")).strip(), str(data.get("category", "")).strip()
    description = str(data.get("description", "")).strip()
    icon = str(data.get("icon", "⌖")).strip() or "⌖"
    if not name or not category:
        return jsonify(error="Name and category are required."), 400
    try:
        lat, lng = read_coords(data)
    except ValueError:
        return jsonify(error="Enter valid latitude and longitude, or leave both blank."), 400
    import uuid
    place_id = uuid.uuid4().hex[:12]
    with connect_db() as db:
        db.execute("INSERT INTO places (id,name,category,icon,description,latitude,longitude) VALUES (?,?,?,?,?,?,?)",
                   (place_id, name, category, icon, description, lat, lng))
    return jsonify(id=place_id, name=name, category=category, icon=icon, description=description, latitude=lat, longitude=lng), 201

@app.put("/api/places/<place_id>")
def update_place(place_id):
    data = request.get_json(silent=True) or {}
    name, category = str(data.get("name", "")).strip(), str(data.get("category", "")).strip()
    description = str(data.get("description", "")).strip()
    icon = str(data.get("icon", "⌖")).strip() or "⌖"
    if not name or not category:
        return jsonify(error="Name and category are required."), 400
    try:
        lat, lng = read_coords(data)
    except ValueError:
        return jsonify(error="Enter valid latitude and longitude, or leave both blank."), 400
    with connect_db() as db:
        cur = db.execute("UPDATE places SET name=?,category=?,icon=?,description=?,latitude=?,longitude=? WHERE id=?",
                         (name, category, icon, description, lat, lng, place_id))
        if cur.rowcount == 0:
            return jsonify(error="Facility not found."), 404
    return jsonify(ok=True)

@app.delete("/api/places/<place_id>")
def delete_place(place_id):
    with connect_db() as db:
        cur = db.execute("DELETE FROM places WHERE id=?", (place_id,))
        if cur.rowcount == 0:
            return jsonify(error="Facility not found."), 404
    return jsonify(ok=True)

init_db()
if __name__ == "__main__":
    print("KTU Smart Campus is running at http://127.0.0.1:5000")
    print(f"SQLite database: {DB_PATH}")
    print(f"Admin login -> username: admin  password: {ADMIN_PASSWORD}")
    app.run(host="127.0.0.1", port=5000, debug=False)
