import os
from flask import Flask, redirect, url_for, render_template
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash

db = SQLAlchemy()


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-change-me")
    # PostgreSQL on the server, SQLite for local development
    db_url = os.environ.get("DATABASE_URL", "sqlite:///notenest.db")
    if db_url.startswith("postgres://"):
        db_url = db_url.replace("postgres://", "postgresql://", 1)
    app.config["SQLALCHEMY_DATABASE_URI"] = db_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    from models import User
    with app.app_context():
        db.create_all()
        # Seed a demo account so the app is usable immediately
        if not User.query.filter_by(email="demo@notenest.app").first():
            demo = User(name="Demo Student", email="demo@notenest.app",
                        password_hash=generate_password_hash("demo1234"))
            db.session.add(demo)
            db.session.commit()

    from blueprints.auth import auth_bp, current_user
    from blueprints.main import main_bp
    from blueprints.notes import notes_bp
    from blueprints.subjects import subjects_bp
    from blueprints.tasks import tasks_bp
    from blueprints.progress import progress_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(notes_bp, url_prefix="/notes")
    app.register_blueprint(subjects_bp, url_prefix="/subjects")
    app.register_blueprint(tasks_bp, url_prefix="/tasks")
    app.register_blueprint(progress_bp, url_prefix="/progress")

    @app.context_processor
    def inject_user():
        """Make the logged-in user available in every template (sidebar, etc.)."""
        try:
            return {"user": current_user()}
        except Exception:
            return {"user": None}

    @app.route("/")
    def index():
        from flask import session
        if "uid" in session:
            return redirect(url_for("main.dashboard"))
        return render_template("landing.html")

    @app.errorhandler(404)
    def not_found(e):
        return render_template("404.html"), 404

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)