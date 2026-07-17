"""
Application factory for StudyMind AI.

Keeping construction in a factory (rather than a global `app = Flask(...)`)
means we can spin up isolated instances for tests, run multiple configs,
and avoid circular imports between blueprints/extensions/models.
"""
import logging
import os

from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_wtf import CSRFProtect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from app.config import get_config

# --- Extensions (instantiated here, bound to the app in create_app) ---
db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
csrf = CSRFProtect()
limiter = Limiter(key_func=get_remote_address)


def create_app(config_name: str | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(get_config(config_name))

    _ensure_directories(app)
    _configure_logging(app)

    # --- Bind extensions ---
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "info"
    csrf.init_app(app)
    limiter.init_app(app)

    # --- Models must be imported before blueprints/user_loader use them ---
    from app.models import user, pdf, chunk, chat, message, flashcard, quiz, bookmark, settings, study_session  # noqa

    @login_manager.user_loader
    def load_user(user_id):
        return user.User.query.get(int(user_id))

    _register_blueprints(app)
    _register_error_handlers(app)
    _register_template_filters(app)

    return app


def _ensure_directories(app: Flask) -> None:
    for key in ("UPLOAD_FOLDER", "INDEX_FOLDER", "PROCESSED_DATA_FOLDER"):
        os.makedirs(app.config[key], exist_ok=True)
    os.makedirs(app.instance_path, exist_ok=True)


def _configure_logging(app: Flask) -> None:
    level = logging.DEBUG if app.debug else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    app.logger.setLevel(level)


def _register_blueprints(app: Flask) -> None:
    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.pdf import pdf_bp
    from app.routes.chat import chat_bp
    from app.routes.ai_features import ai_bp
    from app.routes.search import search_bp
    from app.routes.settings import settings_bp
    from app.routes.api import api_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(pdf_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(ai_bp)
    app.register_blueprint(search_bp)
    app.register_blueprint(settings_bp)
    app.register_blueprint(api_bp)


def _register_error_handlers(app: Flask) -> None:
    @app.errorhandler(404)
    def not_found(_e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(403)
    def forbidden(_e):
        return render_template("errors/403.html"), 403

    @app.errorhandler(413)
    def too_large(_e):
        return render_template("errors/413.html"), 413

    @app.errorhandler(500)
    def server_error(e):
        app.logger.exception("Unhandled server error: %s", e)
        return render_template("errors/500.html"), 500


def _register_template_filters(app: Flask) -> None:
    from app.utils.helpers import format_filesize, format_datetime, time_ago

    app.jinja_env.filters["filesize"] = format_filesize
    app.jinja_env.filters["datetime"] = format_datetime
    app.jinja_env.filters["time_ago"] = time_ago
