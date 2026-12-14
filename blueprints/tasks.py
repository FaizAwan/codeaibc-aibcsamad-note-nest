from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from blueprints.auth import login_required, current_user
from models import Task, Subject
from app import db

tasks_bp = Blueprint("tasks", __name__)


@tasks_bp.route("/")
@login_required
def list_tasks():
    user = current_user()
    show = request.args.get("show", "pending")
    kind = request.args.get("kind", "all")
    query = Task.query.filter_by(user_id=user.id)
    if show in ("pending", "done"):
        query = query.filter_by(status=show)
    if kind in ("task", "assignment"):
        query = query.filter_by(kind=kind)
    tasks = query.order_by(Task.due_date.isnot(None), Task.due_date,
                           Task.priority.desc() if False else Task.id.desc()).all()
    # sort: overdue/due first, then priority
    prio = {"high": 0, "medium": 1, "low": 2}
    tasks.sort(key=lambda t: (t.due_date or date.max, prio.get(t.priority, 1)))
    subjects = Subject.query.filter_by(user_id=user.id).order_by(Subject.name).all()
    return render_template("tasks.html", tasks=tasks, subjects=subjects, show=show, kind=kind, today=date.today())


@tasks_bp.route("/new", methods=["POST"])
@login_required
def new_task():
    user = current_user()
    title = (request.form.get("title") or "").strip()
    due = request.form.get("due_date") or None
    if not title:
        flash("Task needs a title.", "warning")
        return redirect(url_for("tasks.list_tasks"))
    task = Task(
        user_id=user.id,
        subject_id=request.form.get("subject_id", type=int) or None,
        title=title,
        kind=request.form.get("kind") if request.form.get("kind") in ("task", "assignment") else "task",
        priority=request.form.get("priority") if request.form.get("priority") in ("low", "medium", "high") else "medium",
        due_date=date.fromisoformat(due) if due else None,
    )
    db.session.add(task)
    db.session.commit()
    flash("Task added.", "success")
    return redirect(url_for("tasks.list_tasks"))


@tasks_bp.route("/<int:task_id>/toggle", methods=["POST"])
@login_required
def toggle_task(task_id):
    user = current_user()
    task = db.session.get(Task, task_id)
    if not task or task.user_id != user.id:
        abort(404)
    task.status = "done" if task.status == "pending" else "pending"
    db.session.commit()
    return redirect(request.referrer or url_for("tasks.list_tasks"))


@tasks_bp.route("/<int:task_id>/delete", methods=["POST"])
@login_required
def delete_task(task_id):
    user = current_user()
    task = db.session.get(Task, task_id)
    if not task or task.user_id != user.id:
        abort(404)
    db.session.delete(task)
    db.session.commit()
    flash("Task deleted.", "success")
    return redirect(url_for("tasks.list_tasks"))