# NoteNest – Student Notes Organizer

A full-stack Flask web app for students: notes, subjects, tasks & assignments, and study-time tracking.

## Tech
- Python + Flask (Blueprints), Flask-SQLAlchemy, Werkzeug password hashing, session auth
- Bootstrap 5 + Font Awesome + custom CSS (responsive, mobile drawer sidebar)
- PostgreSQL in production (via `DATABASE_URL`), SQLite for local development

## Folder structure
```
app.py                 # app factory, blueprint registration, demo seed
models.py              # User, Subject, Note, Task, StudySession
blueprints/            # auth, main (dashboard), notes, subjects, tasks, progress
templates/             # Jinja2 pages
static/css, static/js  # design system + front-end behaviour
database/schema.sql    # reference schema
index.html             # static browser demo (preview only, localStorage)
```

## Run locally
```
pip install -r requirements.txt
python app.py            # http://127.0.0.1:5000
```
Demo login: `demo@notenest.app` / `demo1234` (seeded automatically).

## API / routes
| Method | Path | Purpose |
|---|---|---|
| GET/POST | /register, /login | Auth (sessions) |
| GET | /logout | End session |
| GET | /dashboard | KPIs, upcoming tasks, pinned/recent notes |
| GET | /notes/ | List + search (`?q=`, `?subject=`, `?tag=`) |
| GET/POST | /notes/new, /notes/<id>/edit | Create/edit notes |
| POST | /notes/<id>/pin, /notes/<id>/delete | Pin / delete |
| GET/POST | /subjects/ (+ /new, /<id>/edit, /<id>/delete) | Subject CRUD |
| GET/POST | /tasks/ (+ /new, /<id>/toggle, /<id>/delete) | Tasks & assignments |
| GET | /progress/ | Study stats, 7-day chart, per-subject time |
| POST | /progress/log, /progress/<id>/delete | Log / remove sessions |

All protected routes check the session user; every write verifies record ownership.