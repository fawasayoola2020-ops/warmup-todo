Markdown
# WarmUp To-Do

A multi-user Flask to-do application built for the African Technology Forum (ATF) project, supporting authentication, per-user lists, inline list renaming, item CRUD with open/done counts, and cascade deletes.

## Tech Stack
- **Backend:** Python, Flask, Flask-SQLAlchemy
- **Database:** SQLite (local development via `instance/`)
- **Frontend:** Server-rendered Jinja2 templates (`templates/`), CSS (`static/style.css`)
- **Testing:** Python `unittest` (`tests/test_items.py`, `tests/test_lists.py`)

## Hosting & Deployment
- **Live URL:** https://warmup-todo.onrender.com (Render Free web service; cold starts after idle periods can take up to ~1 minute). 
- **Required environment variables:** `SECRET_KEY` (strong random value in production) and `DATABASE_URL` (if switching off local SQLite).

## Local Setup
1. Clone the repository and enter the project directory:
   ```powershell
   git clone [https://github.com/fawasayoola2020-ops/warmup-todo.git](https://github.com/fawasayoola2020-ops/warmup-todo.git)
   cd warmup-todo
Create and activate a virtual environment:

PowerShell
python -m venv venv
.\venv\Scripts\Activate.ps1
Install dependencies:

PowerShell
pip install -r requirements.txt
Run the test suite:

PowerShell
python -m unittest discover -s tests -p "test_*.py" -v
Start the development server:

PowerShell
python app.py
Open http://127.0.0.1:5000.

Test Account Notes
Register a dedicated demo account on the deployed app before submitting, or seed one with at least one list containing both open and completed items.

Do not commit real credentials or production .env secrets to the repository.

Cross-user ownership checks return 404 when attempting to view, rename, delete, or modify another user's lists or items.

Known Issues & Limitations
Ephemeral SQLite on free hosts: File-based SQLite data can reset on container restarts/redeploys unless backed by managed PostgreSQL or a persistent disk.

Branch/PR verification: Confirm tests/test_lists.py is merged into origin/main and the live HTTPS URL is updated here before final submission.

Local dev server: python app.py is for local testing; use a production WSGI server (such as Gunicorn) on the hosted target.