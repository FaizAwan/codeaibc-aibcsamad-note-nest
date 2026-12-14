from datetime import date, timedelta
from flask import Blueprint, render_template
from blueprints.auth import login_required, current_user
from models import Note, Task, Subject, StudySession

main_bp = Blueprint("main", __name__)


@main_bp.route("/dashboard")
@login_required
def dashboard():
    user = current_user()
    today = date.today()
    week_end = today + timedelta(days=7)

    upcoming = (Task.query.filter_by(user_id=user.id, status="pending")
                .filter(Task.due_date.isnot(None), Task.due_date >= today)
                .order_by(Task.due_date).limit(6).all())
    overdue = (Task.query.filter_by(user_id=user.id, status="pending")
               .filter(Task.due_date < today).order_by(Task.due_date).all())
    pinned = Note.query.filter_by(user_id=user.id, pinned=True).order_by(Note.updated_at.desc()).limit(4).all()
    recent_notes = (Note.query.filter_by(user_id=user.id)
                    .order_by(Note.updated_at.desc()).limit(4).all())

    week_start = today - timedelta(days=today.weekday())
    minutes_week = sum(s.minutes for s in StudySession.query
                       .filter_by(user_id=user.id)
                       .filter(StudySession.session_date >= week_start).all())

    stats = {
        "notes": Note.query.filter_by(user_id=user.id).count(),
        "subjects": Subject.query.filter_by(user_id=user.id).count(),
        "pending": Task.query.filter_by(user_id=user.id, status="pending").count(),
        "done": Task.query.filter_by(user_id=user.id, status="done").count(),
        "minutes_week": minutes_week,
    }
    return render_template("dashboard.html", user=user, stats=stats,
                           upcoming=upcoming, overdue=overdue,
                           pinned=pinned, recent_notes=recent_notes,
                           today=today, week_end=week_end)