from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models import User
from app import db

auth_bp = Blueprint("auth", __name__)


def login_required(view):
    """Decorator: redirect guests to the login page."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "uid" not in session:
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)
    return wrapped


def current_user():
    if "uid" not in session:
        return None
    return db.session.get(User, session["uid"])


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        if not name or not email or len(password) < 6:
            flash("Please fill all fields (password at least 6 characters).", "warning")
        elif User.query.filter_by(email=email).first():
            flash("That email is already registered.", "warning")
        else:
            user = User(name=name, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            session["uid"] = user.id
            flash(f"Welcome to NoteNest, {user.name.split()[0]}!", "success")
            return redirect(url_for("main.dashboard"))
    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            session["uid"] = user.id
            return redirect(url_for("main.dashboard"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))