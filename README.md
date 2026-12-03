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

The SQL file is a relational deployment reference; the running prototype uses SQLite for accounts and keeps its sample platform data in memory.

## Deployment

PathBridge can be deployed as one web service. The backend serves both the API and `frontend/index.html`.

1. Deploy the repository with `render.yaml` or set the Linux start command to:
   ```bash
   cd backend && gunicorn app:app --bind 0.0.0.0:$PORT
   ```
   Windows-compatible production startup:
   ```bash
   cd backend
   waitress-serve --listen=0.0.0.0:5000 app:app
   ```
2. Set `CORS_ORIGINS` to the public HTTPS origin when frontend and API are on separate origins.
3. Set `PATHBRIDGE_DB_PATH` to persistent storage. For SQLite on Render, use a persistent disk mounted at `/var/data` and set the value to `/var/data/pathbridge.sqlite3`.
4. Keep `FLASK_DEBUG=0` in production.

Use HTTPS and a managed production database with backups before a public launch. Add rate limiting, account recovery, and abuse protections for production accounts.
