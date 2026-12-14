from datetime import datetime, date
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

from app import db


class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(200), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(300), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    subjects = db.relationship("Subject", backref="user", cascade="all, delete-orphan", lazy=True)
    notes = db.relationship("Note", backref="user", cascade="all, delete-orphan", lazy=True)
    tasks = db.relationship("Task", backref="user", cascade="all, delete-orphan", lazy=True)
    sessions = db.relationship("StudySession", backref="user", cascade="all, delete-orphan", lazy=True)

    def set_password(self, raw):
        self.password_hash = generate_password_hash(raw)

    def check_password(self, raw):
        return check_password_hash(self.password_hash, raw)


class Subject(db.Model):
    __tablename__ = "subjects"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    color = db.Column(db.String(20), default="#4f46e5")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    notes = db.relationship("Note", backref="subject", cascade="all, delete-orphan", lazy=True)
    tasks = db.relationship("Task", backref="subject", lazy=True)
    study_sessions = db.relationship("StudySession", backref="subject", lazy=True)


class Note(db.Model):
    __tablename__ = "notes"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id", ondelete="SET NULL"))
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, default="")
    tags = db.Column(db.String(300), default="")
    pinned = db.Column(db.Boolean, default=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @property
    def tag_list(self):
        return [t.strip() for t in (self.tags or "").split(",") if t.strip()]


class Task(db.Model):
    __tablename__ = "tasks"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id", ondelete="SET NULL"))
    title = db.Column(db.String(250), nullable=False)
    kind = db.Column(db.String(20), default="task")  # task | assignment
    priority = db.Column(db.String(10), default="medium")  # low | medium | high
    status = db.Column(db.String(15), default="pending")  # pending | done
    due_date = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def is_overdue(self):
        return self.status == "pending" and self.due_date and self.due_date < date.today()


class StudySession(db.Model):
    __tablename__ = "study_sessions"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id", ondelete="SET NULL"))
    session_date = db.Column(db.Date, default=date.today, nullable=False)
    minutes = db.Column(db.Integer, nullable=False)
    note = db.Column(db.String(250), default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)