"""
Flask application factory with blueprint organization
"""

import logging
from flask import Flask

from .config import WEBHOOK_SECRET
from .blueprints.main import main_bp
from .blueprints.auth import auth_bp
from .blueprints.drive import drive_bp
from .blueprints.webhooks import webhook_bp

logger = logging.getLogger(__name__)


def create_app():
    """Create and configure the Flask application"""
    app = Flask(__name__)
    app.secret_key = WEBHOOK_SECRET  # Used for session management

    # Register blueprints
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(drive_bp)
    app.register_blueprint(webhook_bp)

    logger.info("Flask app created with blueprints registered")

    return app
