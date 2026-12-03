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

## Accounts & Authentication

- Start the Flask API before opening the frontend. New users can register with a name, unique login ID, email, account type, and password; login accepts the login ID or email.
- Passwords are stored as salted Werkzeug password hashes, never as plain text. The API issues a random bearer token and stores only its hash; sessions expire after 30 days and are revoked when the user logs out.
- Account and profile records are stored in `backend/pathbridge.sqlite3` by default. This local database is ignored by Git. Set `PATHBRIDGE_DB_PATH` to choose another database file.
- `/api/profile` and the platform API routes require the bearer token. Registration and login are available at `/api/auth/register` and `/api/auth/login`.
- Registration roles are student, counselor, trainer, or employer. Administrator access cannot be self-assigned.

The SQL file is a relational deployment reference; the running prototype uses SQLite for accounts and keeps its sample platform data in memory. For a public deployment, use HTTPS, configure a restricted CORS origin, use a managed production database, and add account recovery and abuse protections before launch.
