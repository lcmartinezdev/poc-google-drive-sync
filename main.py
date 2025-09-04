"""
Google Drive Sync Webhook Service
Entry point for the application
"""

import logging
from src.app import create_app
from src.config import PORT, LOG_LEVEL

# Configure logging
logging.basicConfig(level=getattr(logging, LOG_LEVEL))
logger = logging.getLogger(__name__)


def main():
    """
    Main function to run the Flask application
    """
    app = create_app()
    logger.info(f"Starting Google Drive Sync Webhook Service on port {PORT}")

    # In production, you would use a proper WSGI server like Gunicorn
    app.run(host="0.0.0.0", port=PORT, debug=False)


if __name__ == "__main__":
    main()
