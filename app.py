"""RADHA application factory. Run with:  python app.py"""
import logging
import os
import secrets
from pathlib import Path

from flask import Flask, render_template
from flask_login import current_user
from flask_wtf.csrf import CSRFError

from config import BASE_DIR, ProductionConfig, get_config
from extensions import csrf, db, login_manager


def create_app(config_object=None) -> Flask:
    app = Flask(__name__)
    cfg = config_object or get_config()
    app.config.from_object(cfg)

    if not app.config.get("SECRET_KEY"):
        if isinstance(cfg, type) and issubclass(cfg, ProductionConfig):
            raise RuntimeError("SECRET_KEY must be set in production. See .env.example.")
        app.config["SECRET_KEY"] = secrets.token_hex(32)
        logging.warning("SECRET_KEY not set: using a temporary key. Sessions reset on restart. Set it in .env.")

    Path(BASE_DIR, "instance").mkdir(exist_ok=True)

    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to continue."
    login_manager.login_message_category = "info"
    login_manager.session_protection = "strong"

    from database import models  # noqa: F401  (registers models)

    @login_manager.user_loader
    def load_user(user_id):
        user = db.session.get(models.User, int(user_id)) if str(user_id).isdigit() else None
        return user if user and user.is_active else None

    from routes import admin, appointments, articles, assistant, auth, clinics, main
    from routes import api, frontend

    for module in (main, auth, clinics, appointments, articles, assistant, admin, api, frontend):
        app.register_blueprint(module.bp)

    @app.template_filter("paragraphs")
    def paragraphs(text):
        return [p.strip() for p in (text or "").split("\n\n") if p.strip()]

    @app.context_processor
    def inject_globals():
        return {"APP_NAME": "RADHA"}

    @app.after_request
    def security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "same-origin"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; img-src 'self' data: https:; "
            "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com; "
            "font-src 'self' data: https://fonts.gstatic.com https://cdn.jsdelivr.net; "
            "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
            "frame-ancestors 'none'; form-action 'self'; base-uri 'self'"
        )
        if current_user.is_authenticated:
            response.headers["Cache-Control"] = "no-store"
        return response

    def error_page(code, title, message):
        return render_template("error.html", code=code, title=title, message=message), code

    @app.errorhandler(CSRFError)
    def csrf_error(_e):
        return error_page(400, "Form expired", "Your form session expired. Go back, refresh the page and try again.")

    @app.errorhandler(403)
    def forbidden(_e):
        return error_page(403, "Access denied", "Your account does not have permission to open this page.")

    @app.errorhandler(404)
    def not_found(_e):
        return error_page(404, "Page not found", "We could not find that page. It may have been moved or removed.")

    @app.errorhandler(413)
    def too_large(_e):
        return error_page(413, "Request too large", "The data you sent was too large.")

    @app.errorhandler(500)
    def server_error(_e):
        db.session.rollback()
        return error_page(500, "Something went wrong", "An unexpected error occurred. Please try again.")

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(debug=os.environ.get("RADHA_ENV", "development") != "production")
