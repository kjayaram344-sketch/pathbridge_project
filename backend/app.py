"""
PathBridge Flask REST API
Supports: Registration/Profile, At-Risk EWS Prediction, Scholarships,
Skill Courses, Career Guidance, Job Matching, Mentorship, and Analytics.
"""
import os
import sys
from flask import Flask, jsonify, request
from flask_cors import CORS

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "ml")))
from dropout_and_recommender import train_dropout_model, predict_dropout_risk, recommend_by_skills

app = Flask(__name__)
CORS(app)

RF_MODEL = train_dropout_model()

# In-memory store for quick local prototyping (replace with MySQL/PostgreSQL via SQLAlchemy)
DB = {
    "users": [
        {
            "id": 1,
            "name": "Aarav Sharma",
            "role": "student",
            "education": "12th Grade",
            "location": "Guntur, Andhra Pradesh",
            "skills": "HTML, CSS, Basic Python, Communication, MS Excel",
            "career_goal": "Junior Web Developer"
        }
    ],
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


@app.route("/api/profile", methods=["GET", "POST"])
def profile():
    if request.method == "POST":
        payload = request.get_json(force=True)
        DB["users"][0].update(payload)
        return jsonify({"message": "Profile updated", "profile": DB["users"][0]})
    return jsonify(DB["users"][0])


@app.route("/api/ews/predict", methods=["POST"])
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
def ews_students():
    if request.method == "POST":
        item = request.get_json(force=True)
        DB["at_risk_students"].insert(0, item)
        return jsonify(item), 201
    return jsonify(DB["at_risk_students"])


@app.route("/api/scholarships", methods=["GET"])
def get_scholarships():
    return jsonify(DB["scholarships"])


@app.route("/api/courses", methods=["GET"])
def get_courses():
    return jsonify(DB["courses"])


@app.route("/api/opportunities", methods=["GET", "POST"])
def opportunities():
    if request.method == "POST":
        opp = request.get_json(force=True)
        DB["opportunities"].insert(0, opp)
        return jsonify(opp), 201
    user_skills = DB["users"][0].get("skills", "")
    ranked = recommend_by_skills(user_skills, DB["opportunities"], text_key="required_skills")
    return jsonify(ranked)


@app.route("/api/mentorship/logs", methods=["GET", "POST"])
def mentorship_logs():
    if request.method == "POST":
        entry = request.get_json(force=True)
        DB["mentorship_logs"].insert(0, entry)
        return jsonify(entry), 201
    return jsonify(DB["mentorship_logs"])


@app.route("/api/analytics", methods=["GET"])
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


if __name__ == "__main__":
    app.run(debug=True, port=5000)
