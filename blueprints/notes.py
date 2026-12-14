from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from blueprints.auth import login_required, current_user
from models import Note, Subject
from app import db

notes_bp = Blueprint("notes", __name__)


@notes_bp.route("/")
@login_required
def list_notes():
    user = current_user()
    q = (request.args.get("q") or "").strip()
    subject_id = request.args.get("subject", type=int)
    tag = (request.args.get("tag") or "").strip()

    query = Note.query.filter_by(user_id=user.id)
    if q:
        like = f"%{q}%"
        query = query.filter(db.or_(Note.title.ilike(like), Note.content.ilike(like), Note.tags.ilike(like)))
    if subject_id:
        query = query.filter_by(subject_id=subject_id)
    if tag:
        query = query.filter(Note.tags.ilike(f"%{tag}%"))

    notes = query.order_by(Note.pinned.desc(), Note.updated_at.desc()).all()
    subjects = Subject.query.filter_by(user_id=user.id).order_by(Subject.name).all()
    return render_template("notes.html", notes=notes, subjects=subjects, q=q,
                           subject_id=subject_id, tag=tag)


@notes_bp.route("/new", methods=["GET", "POST"])
@login_required
def new_note():
    user = current_user()
    subjects = Subject.query.filter_by(user_id=user.id).order_by(Subject.name).all()
    if request.method == "POST":
        title = (request.form.get("title") or "").strip()
        if not title:
            flash("A note needs a title.", "warning")
        else:
            note = Note(
                user_id=user.id,
                subject_id=request.form.get("subject_id", type=int) or None,
                title=title,
                content=request.form.get("content") or "",
                tags=(request.form.get("tags") or "").strip(),
                pinned=bool(request.form.get("pinned")),
            )
            db.session.add(note)
            db.session.commit()
            flash("Note created.", "success")
            return redirect(url_for("notes.list_notes"))
    return render_template("note_form.html", note=None, subjects=subjects)


@notes_bp.route("/<int:note_id>/edit", methods=["GET", "POST"])
@login_required
def edit_note(note_id):
    user = current_user()
    note = db.session.get(Note, note_id)
    if not note or note.user_id != user.id:
        abort(404)
    subjects = Subject.query.filter_by(user_id=user.id).order_by(Subject.name).all()
    if request.method == "POST":
        title = (request.form.get("title") or "").strip()
        if not title:
            flash("A note needs a title.", "warning")
        else:
            note.title = title
            note.subject_id = request.form.get("subject_id", type=int) or None
            note.content = request.form.get("content") or ""
            note.tags = (request.form.get("tags") or "").strip()
            note.pinned = bool(request.form.get("pinned"))
            db.session.commit()
            flash("Note updated.", "success")
            return redirect(url_for("notes.list_notes"))
    return render_template("note_form.html", note=note, subjects=subjects)


@notes_bp.route("/<int:note_id>/pin", methods=["POST"])
@login_required
def toggle_pin(note_id):
    user = current_user()
    note = db.session.get(Note, note_id)
    if not note or note.user_id != user.id:
        abort(404)
    note.pinned = not note.pinned
    db.session.commit()
    return redirect(url_for("notes.list_notes"))


@notes_bp.route("/<int:note_id>/delete", methods=["POST"])
@login_required
def delete_note(note_id):
    user = current_user()
    note = db.session.get(Note, note_id)
    if not note or note.user_id != user.id:
        abort(404)
    db.session.delete(note)
    db.session.commit()
    flash("Note deleted.", "success")
    return redirect(url_for("notes.list_notes"))