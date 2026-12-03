"""
PathBridge Flask REST API
Supports: Registration/Profile, At-Risk EWS Prediction, Scholarships,
Skill Courses, Career Guidance, Job Matching, Mentorship, and Analytics.
"""
import os
import sys
import hashlib
import re
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from functools import wraps

from flask import Flask, g, jsonify, request, send_from_directory
from flask_cors import CORS
from werkzeug.security import check_password_hash, generate_password_hash

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "ml")))
from dropout_and_recommender import train_dropout_model, predict_dropout_risk, recommend_by_skills

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": os.environ.get("CORS_ORIGINS", "*").split(",")}})

DATABASE_PATH = os.environ.get(
    "PATHBRIDGE_DB_PATH",
    os.path.join(os.path.dirname(__file__), "pathbridge.sqlite3"),
)
ALLOWED_ROLES = {"student", "counselor", "trainer", "employer"}
SESSION_DAYS = 30


@contextmanager
def database():
    parent = os.path.dirname(os.path.abspath(DATABASE_PATH))
    os.makedirs(parent, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database():
    with database() as connection:
        connection.execute(
            """CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                login_id TEXT NOT NULL COLLATE NOCASE UNIQUE,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL COLLATE NOCASE UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'student',
                education_level TEXT NOT NULL DEFAULT '',
                skills TEXT NOT NULL DEFAULT '',
                interests TEXT NOT NULL DEFAULT '',
                career_goal TEXT NOT NULL DEFAULT '',
                location TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )"""
        )
        connection.execute(
            """CREATE TABLE IF NOT EXISTS sessions (
                token_hash TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                expires_at TEXT NOT NULL
            )"""
        )

        demo_accounts = (
            ("salman", "Salman", "salman@pathbridge.demo", "salman@123", "student"),
            ("vamsi", "Vamsi", "vamsi@pathbridge.demo", "vamsi@123", "counselor"),
        )
        for login_id, full_name, email, password, role in demo_accounts:
            connection.execute(
                """INSERT OR IGNORE INTO users
                   (login_id, full_name, email, password_hash, role)
                   VALUES (?, ?, ?, ?, ?)""",
                (login_id, full_name, email, generate_password_hash(password), role),
            )


def public_user(row):
    return {
        "id": row["id"],
        "login_id": row["login_id"],
        "name": row["full_name"],
        "email": row["email"],
        "role": row["role"],
        "education": row["education_level"],
        "skills": [skill.strip() for skill in row["skills"].split(",") if skill.strip()],
        "interests": [interest.strip() for interest in row["interests"].split(",") if interest.strip()],
        "careerGoal": row["career_goal"],
        "location": row["location"],
    }


def issue_session(connection, user_id):
    token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    expires_at = (datetime.now(timezone.utc) + timedelta(days=SESSION_DAYS)).isoformat()
    connection.execute(
        "INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)",
        (token_hash, user_id, expires_at),
    )
    return token


def login_required(handler):
    @wraps(handler)
    def wrapped(*args, **kwargs):
        authorization = request.headers.get("Authorization", "")
        scheme, _, token = authorization.partition(" ")
        if scheme.lower() != "bearer" or not token:
            return jsonify({"error": "Please log in to continue."}), 401

        token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
        now = datetime.now(timezone.utc).isoformat()
        with database() as connection:
            row = connection.execute(
                """SELECT users.* FROM sessions
                   JOIN users ON users.id = sessions.user_id
                   WHERE sessions.token_hash = ? AND sessions.expires_at > ?""",
                (token_hash, now),
            ).fetchone()
            if row is None:
                connection.execute("DELETE FROM sessions WHERE token_hash = ?", (token_hash,))
                return jsonify({"error": "Your session has expired. Please log in again."}), 401
            g.current_user = public_user(row)
        return handler(*args, **kwargs)

    return wrapped


def auth_response(connection, user_row, status=200):
    token = issue_session(connection, user_row["id"])
    return jsonify({"token": token, "user": public_user(user_row)}), status


initialize_database()

RF_MODEL = train_dropout_model()

# Account/profile data is stored in SQLite; other module data remains in-memory prototype data.
DB = {
    "users": [],
    "at_risk_students": [
        {"id": "STU-101", "name": "Kiranmai Reddy", "grade": "Class 10", "attendance": 58, "academic": 48, "financial": 4, "engagement": 40, "risk_score": 84, "tier": "High", "intervention": "Pending"},
        {"id": "STU-102", "name": "Mohammed Imran", "grade": "Class 12", "attendance": 68, "academic": 55, "financial": 3, "engagement": 52, "risk_score": 66, "tier": "Medium", "intervention": "Counseling Scheduled"}
    ],
    "scholarships": [
        {"id": "SUP-1", "title": "National Means-cum-Merit Scholarship", "category": "Scholarship", "provider": "Ministry of Education", "amount": "INR 12,000 / yr", "eligibility": "Class 9-12, family income < 3.5L"},
        {"id": "SUP-2", "title": "PMKVY 4.0 Skill Training Stipend", "category": "Welfare Scheme", "provider": "Skill India / NSDC", "amount": "Free Training + Cert", "eligibility": "Youth aged 15-45"}
    ],
    "courses": [
        {"id": "CRS-1", "title": "Web Development Fundamentals", "category": "Technical", "level": "Beginner", "duration": "6 Weeks", "required_skills": "HTML CSS JavaScript"},
        {"id": "CRS-2", "title": "Python for Data & Automation", "category": "Technical", "level": "Intermediate", "duration": "8 Weeks", "required_skills": "Python Data Analysis"}
    ],
    "opportunities": [
        {"id": "JOB-1", "title": "Frontend Web Intern", "org": "Coastal Tech Solutions", "type": "Internship", "location": "Guntur / Hybrid", "stipend": "INR 10,000 / mo", "required_skills": "HTML CSS JavaScript Communication"},
        {"id": "JOB-2", "title": "IT & Data Operations Apprentice", "org": "NavaBharath Logistics", "type": "Apprenticeship", "location": "Vijayawada", "stipend": "INR 12,500 / mo", "required_skills": "MS Excel Python Communication"}
    ],
    "mentorship_logs": []
}


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "platform": "PathBridge API"})


@app.route("/api/auth/register", methods=["POST"])
def register():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Send registration details as a JSON object."}), 400
    name = str(payload.get("name", "")).strip()
    login_id = str(payload.get("login_id", "")).strip()
    email = str(payload.get("email", "")).strip().lower()
    password = payload.get("password", "")
    role = str(payload.get("role", "student")).strip().lower()

    if len(name) < 2 or len(name) > 120:
        return jsonify({"error": "Enter a name between 2 and 120 characters."}), 400
    if not re.fullmatch(r"[A-Za-z0-9_.-]{3,32}", login_id):
        return jsonify({"error": "Login ID must be 3–32 characters (letters, numbers, ., _, or -)."}), 400
    if len(email) > 160 or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
        return jsonify({"error": "Enter a valid email address."}), 400
    if not isinstance(password, str) or len(password) < 8 or len(password) > 128:
        return jsonify({"error": "Password must be between 8 and 128 characters."}), 400
    if role not in ALLOWED_ROLES:
        return jsonify({"error": "Choose a valid account role."}), 400

    with database() as connection:
        try:
            connection.execute(
                """INSERT INTO users (login_id, full_name, email, password_hash, role)
                   VALUES (?, ?, ?, ?, ?)""",
                (login_id, name, email, generate_password_hash(password), role),
            )
        except sqlite3.IntegrityError:
            return jsonify({"error": "That login ID or email is already registered."}), 409
        user = connection.execute(
            "SELECT * FROM users WHERE login_id = ?", (login_id,)
        ).fetchone()
        return auth_response(connection, user, 201)


@app.route("/api/auth/login", methods=["POST"])
def login():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Send login details as a JSON object."}), 400
    identifier = str(payload.get("login_id", "")).strip()
    password = payload.get("password", "")
    if not identifier or not isinstance(password, str):
        return jsonify({"error": "Enter your login ID or email and password."}), 400

    with database() as connection:
        user = connection.execute(
            "SELECT * FROM users WHERE login_id = ? OR email = ?",
            (identifier, identifier),
        ).fetchone()
        if user is None or not check_password_hash(user["password_hash"], password):
            return jsonify({"error": "Invalid login ID/email or password."}), 401
        return auth_response(connection, user)


@app.route("/api/auth/logout", methods=["POST"])
@login_required
def logout():
    token = request.headers.get("Authorization", "").partition(" ")[2]
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    with database() as connection:
        connection.execute("DELETE FROM sessions WHERE token_hash = ?", (token_hash,))
    return jsonify({"message": "Logged out."})


@app.route("/api/profile", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Send profile details as a JSON object."}), 400
        name = str(payload.get("name", "")).strip()
        if len(name) < 2 or len(name) > 120:
            return jsonify({"error": "Enter a name between 2 and 120 characters."}), 400
        skills = payload.get("skills", [])
        interests = payload.get("interests", [])
        profile_fields = {
            "full_name": name,
            "education_level": str(payload.get("education", ""))[:100],
            "location": str(payload.get("location", ""))[:120],
            "career_goal": str(payload.get("careerGoal", ""))[:160],
            "skills": ", ".join(map(str, skills))[:2000] if isinstance(skills, list) else str(skills)[:2000],
            "interests": ", ".join(map(str, interests))[:2000] if isinstance(interests, list) else str(interests)[:2000],
        }
        with database() as connection:
            connection.execute(
                """UPDATE users SET full_name = :full_name, education_level = :education_level,
                   location = :location, career_goal = :career_goal, skills = :skills,
                   interests = :interests WHERE id = :user_id""",
                {**profile_fields, "user_id": g.current_user["id"]},
            )
            row = connection.execute(
                "SELECT * FROM users WHERE id = ?", (g.current_user["id"],)
            ).fetchone()
        return jsonify({"message": "Profile updated", "profile": public_user(row)})

    return jsonify(g.current_user)


@app.route("/api/ews/predict", methods=["POST"])
@login_required
def ews_predict():
    data = request.get_json(force=True)
    result = predict_dropout_risk(
        RF_MODEL,
        float(data.get("attendance", 75)),
        float(data.get("academic", 65)),
        int(data.get("financial", 2)),
        float(data.get("engagement", 70)),
    )
    return jsonify(result)


@app.route("/api/ews/students", methods=["GET", "POST"])
@login_required
def ews_students():
    if request.method == "POST":
        item = request.get_json(force=True)
        DB["at_risk_students"].insert(0, item)
        return jsonify(item), 201
    return jsonify(DB["at_risk_students"])


@app.route("/api/scholarships", methods=["GET"])
@login_required
def get_scholarships():
    return jsonify(DB["scholarships"])


@app.route("/api/courses", methods=["GET"])
@login_required
def get_courses():
    return jsonify(DB["courses"])


@app.route("/api/opportunities", methods=["GET", "POST"])
@login_required
def opportunities():
    if request.method == "POST":
        opp = request.get_json(force=True)
        DB["opportunities"].insert(0, opp)
        return jsonify(opp), 201
    user_skills = ", ".join(g.current_user.get("skills", []))
    ranked = recommend_by_skills(user_skills, DB["opportunities"], text_key="required_skills")
    return jsonify(ranked)


@app.route("/api/mentorship/logs", methods=["GET", "POST"])
@login_required
def mentorship_logs():
    if request.method == "POST":
        entry = request.get_json(force=True)
        DB["mentorship_logs"].insert(0, entry)
        return jsonify(entry), 201
    return jsonify(DB["mentorship_logs"])


@app.route("/api/analytics", methods=["GET"])
@login_required
def analytics():
    tiers = {"High": 0, "Medium": 0, "Low": 0}
    for s in DB["at_risk_students"]:
        tiers[s.get("tier", "Low")] = tiers.get(s.get("tier", "Low"), 0) + 1
    return jsonify({
        "risk_distribution": tiers,
        "total_courses": len(DB["courses"]),
        "total_scholarships": len(DB["scholarships"]),
        "total_opportunities": len(DB["opportunities"])
    })


@app.route("/")
def frontend():
    frontend_directory = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))
    return send_from_directory(frontend_directory, "index.html")


@app.route("/<path:filename>")
def frontend_assets(filename):
    if filename.startswith("api/"):
        return jsonify({"error": "Not found."}), 404
    frontend_directory = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))
    return send_from_directory(frontend_directory, filename)


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "5000")),
        debug=os.environ.get("FLASK_DEBUG", "0") == "1",
    )
