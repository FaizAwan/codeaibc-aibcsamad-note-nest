from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from blueprints.auth import login_required, current_user
from models import Subject, Note, Task
from app import db

subjects_bp = Blueprint("subjects", __name__)

COLORS = ["#4f46e5", "#0d9488", "#e11d48", "#f59e0b", "#7c3aed", "#0ea5e9", "#16a34a", "#db2777"]


@subjects_bp.route("/")
@login_required
def list_subjects():
    user = current_user()
    subjects = Subject.query.filter_by(user_id=user.id).order_by(Subject.name).all()
    counts = {s.id: {"notes": len(s.notes), "tasks": Task.query.filter_by(subject_id=s.id).count()} for s in subjects}
    return render_template("subjects.html", subjects=subjects, counts=counts, colors=COLORS)


@subjects_bp.route("/new", methods=["POST"])
@login_required
def new_subject():
    user = current_user()
    name = (request.form.get("name") or "").strip()
    color = request.form.get("color") or COLORS[0]
    if not name:
        flash("Subject needs a name.", "warning")
    else:
        db.session.add(Subject(user_id=user.id, name=name, color=color))
        db.session.commit()
        flash("Subject added.", "success")
    return redirect(url_for("subjects.list_subjects"))


@subjects_bp.route("/<int:subject_id>/edit", methods=["POST"])
@login_required
def edit_subject(subject_id):
    user = current_user()
    subject = db.session.get(Subject, subject_id)
    if not subject or subject.user_id != user.id:
        abort(404)
    name = (request.form.get("name") or "").strip()
    if name:
        subject.name = name
        subject.color = request.form.get("color") or subject.color
        db.session.commit()
        flash("Subject updated.", "success")
    return redirect(url_for("subjects.list_subjects"))


@subjects_bp.route("/<int:subject_id>/delete", methods=["POST"])
@login_required
def delete_subject(subject_id):
    user = current_user()
    subject = db.session.get(Subject, subject_id)
    if not subject or subject.user_id != user.id:
        abort(404)
    db.session.delete(subject)
    db.session.commit()
    flash("Subject and its notes were deleted.", "success")
    return redirect(url_for("subjects.list_subjects"))