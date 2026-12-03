# PathBridge — Integrated Education-to-Employment Platform

Full-stack codebase implementing all 8 modules for school dropout prevention and youth employment.

## Folder Structure
- `database/schema.sql` — MySQL / PostgreSQL relational schema
- `ml/dropout_and_recommender.py` — Scikit-learn Random Forest dropout predictor & TF-IDF skill matcher
- `backend/app.py` — Python Flask REST API
- `frontend/index.html` — Responsive single-page frontend

## Quick Start
1. Create a virtual environment and install dependencies:
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Run the backend API:
   ```bash
   python app.py
   ```
3. Open `frontend/index.html` in your browser (or serve with `python -m http.server 8080` inside `frontend/`).
4. Initialize your MySQL/PostgreSQL database using `database/schema.sql` when moving from in-memory prototype to production.
