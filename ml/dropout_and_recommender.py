"""
PathBridge AI/ML Module
- At-Risk Student Identification using Random Forest Classifier
- Course & Career/Job Skill-Match Recommendation Engine
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def train_dropout_model():
    """Train a lightweight Random Forest model on student risk indicators."""
    # Sample training dataset (replace with institutional CSV/DB export in production)
    data = pd.DataFrame([
        {"attendance": 52, "academic": 44, "financial": 5, "engagement": 35, "dropout": 1},
        {"attendance": 58, "academic": 48, "financial": 4, "engagement": 40, "dropout": 1},
        {"attendance": 64, "academic": 52, "financial": 4, "engagement": 45, "dropout": 1},
        {"attendance": 70, "academic": 58, "financial": 3, "engagement": 55, "dropout": 1},
        {"attendance": 76, "academic": 65, "financial": 2, "engagement": 68, "dropout": 0},
        {"attendance": 84, "academic": 74, "financial": 2, "engagement": 78, "dropout": 0},
        {"attendance": 90, "academic": 82, "financial": 1, "engagement": 88, "dropout": 0},
        {"attendance": 94, "academic": 88, "financial": 1, "engagement": 92, "dropout": 0},
    ])
    X = data[["attendance", "academic", "financial", "engagement"]]
    y = data["dropout"]
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X, y)
    return model


def predict_dropout_risk(model, attendance: float, academic: float, financial: int, engagement: float):
    """Return predicted probability (0-100) and risk tier."""
    features = np.array([[attendance, academic, financial, engagement]])
    prob = float(model.predict_proba(features)[0][1]) * 100.0
    score = round(prob, 1)
    tier = "High" if score >= 70 else "Medium" if score >= 45 else "Low"
    return {"risk_score": score, "risk_tier": tier}


def recommend_by_skills(user_skills: str, items: list, text_key: str = "required_skills"):
    """Rank courses or job opportunities by TF-IDF cosine similarity to user skills."""
    if not items:
        return []
    corpus = [user_skills] + [item.get(text_key, "") for item in items]
    vectorizer = TfidfVectorizer()
    tfidf = vectorizer.fit_transform(corpus)
    sims = cosine_similarity(tfidf[0:1], tfidf[1:]).flatten()
    ranked = []
    for item, sim in zip(items, sims):
        enriched = dict(item)
        enriched["match_pct"] = int(round(sim * 100))
        ranked.append(enriched)
    return sorted(ranked, key=lambda x: x["match_pct"], reverse=True)


if __name__ == "__main__":
    rf_model = train_dropout_model()
    print("Sample Prediction:", predict_dropout_risk(rf_model, 60, 50, 4, 42))
    sample_jobs = [
        {"title": "Frontend Web Intern", "required_skills": "HTML CSS JavaScript Communication"},
        {"title": "Data Ops Apprentice", "required_skills": "Excel Python Data Analysis"},
    ]
    print("Job Recommendations:", recommend_by_skills("HTML CSS Python", sample_jobs))
