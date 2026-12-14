from datetime import date, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash
from blueprints.auth import login_required, current_user
from models import StudySession, Subject, Task
from app import db

progress_bp = Blueprint("progress", __name__)


@progress_bp.route("/")
@login_required
def overview():
    user = current_user()
    subjects = Subject.query.filter_by(user_id=user.id).order_by(Subject.name).all()

    # last 7 days chart data
    today = date.today()
    days = [today - timedelta(days=i) for i in range(6, -1, -1)]
    sessions = StudySession.query.filter_by(user_id=user.id).filter(
        StudySession.session_date >= days[0]).all()
    per_day = {d.isoformat(): 0 for d in days}
    for s in sessions:
        per_day[s.session_date.isoformat()] += s.minutes

    per_subject = []
    for sub in subjects:
        total = sum(s.minutes for s in StudySession.query.filter_by(subject_id=sub.id).all())
        per_subject.append({"name": sub.name, "color": sub.color, "minutes": total})
    max_subject = max([p["minutes"] for p in per_subject], default=0)

    total_tasks = Task.query.filter_by(user_id=user.id).count()
    done_tasks = Task.query.filter_by(user_id=user.id, status="done").count()

    recent = (StudySession.query.filter_by(user_id=user.id)
              .order_by(StudySession.session_date.desc(), StudySession.id.desc()).limit(10).all())

    stats = {
        "total_minutes": sum(s.minutes for s in StudySession.query.filter_by(user_id=user.id).all()),
        "week_minutes": sum(per_day.values()),
        "sessions": StudySession.query.filter_by(user_id=user.id).count(),
        "completion": round(done_tasks / total_tasks * 100) if total_tasks else 0,
    }
    return render_template("progress.html", subjects=subjects, days=days,
                           per_day=per_day, per_subject=per_subject,
                           max_subject=max_subject, recent=recent, stats=stats,
                           today=today)


@progress_bp.route("/log", methods=["POST"])
@login_required
def log_session():
    user = current_user()
    minutes = request.form.get("minutes", type=int)
    d = request.form.get("session_date") or date.today().isoformat()
    if not minutes or minutes <= 0 or minutes > 1440:
        flash("Enter minutes between 1 and 1440.", "warning")
        return redirect(url_for("progress.overview"))
    db.session.add(StudySession(
        user_id=user.id,
        subject_id=request.form.get("subject_id", type=int) or None,
        session_date=date.fromisoformat(d),
        minutes=minutes,
        note=(request.form.get("note") or "").strip(),
    ))
    db.session.commit()
    flash("Study session logged.", "success")
    return redirect(url_for("progress.overview"))


@progress_bp.route("/<int:session_id>/delete", methods=["POST"])
@login_required
def delete_session(session_id):
    user = current_user()
    s = db.session.get(StudySession, session_id)
    if not s or s.user_id != user.id:
        return redirect(url_for("progress.overview"))
    db.session.delete(s)
    db.session.commit()
    flash("Session removed.", "success")
    return redirect(url_for("progress.overview"))