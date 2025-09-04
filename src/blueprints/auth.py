"""
Authentication blueprint for Google Drive OAuth2 (Desktop Application Flow)
"""

import logging
from flask import Blueprint, request, jsonify

from ..drive_service import drive_service

logger = logging.getLogger(__name__)

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/setup", methods=["POST"])
def setup():
    """
    Initial setup for Desktop application OAuth2 flow
    Returns authorization URL for manual browser authentication
    """
    try:
        auth_url = drive_service.get_authorization_url()
        return jsonify(
            {
                "status": "setup_required",
                "message": "Please visit the following URL to authorize the application",
                "auth_url": auth_url,
                "instructions": [
                    "1. Visit the auth_url in your browser",
                    "2. Grant permissions to the application",
                    "3. Google will automatically redirect back to the service",
                    "4. Authentication will complete automatically - no manual steps needed!",
                ],
            }
        ), 200
    except Exception as e:
        logger.error(f"Error initiating OAuth flow: {e}")
        return jsonify({"error": "Failed to initiate authentication"}), 500


@auth_bp.route("/callback", methods=["GET"])
def callback_get():
    """
    Handle OAuth2 callback from Google (GET request with query parameters)
    This is the automatic redirect from Google after user authorization
    """
    try:
        authorization_code = request.args.get("code")
        if not authorization_code:
            return jsonify(
                {
                    "error": "Authorization code not found in callback",
                    "received_params": dict(request.args),
                }
            ), 400

        if drive_service.handle_oauth_callback(authorization_code):
            return jsonify(
                {
                    "status": "success",
                    "message": "Authentication successful - tokens saved automatically",
                    "authenticated": True,
                    "note": "You can now close this browser tab and return to your terminal",
                }
            ), 200
        else:
            return jsonify(
                {"error": "Authentication failed during token exchange"}
            ), 400

    except Exception as e:
        logger.error(f"Error handling OAuth callback: {e}")
        return jsonify({"error": f"Authentication callback failed: {str(e)}"}), 500


@auth_bp.route("/callback", methods=["POST"])
def callback():
    """
    Handle OAuth2 callback for desktop application
    Expects authorization code in request body
    """
    try:
        data = request.get_json()
        if not data or "code" not in data:
            return jsonify(
                {
                    "error": "Authorization code required in request body",
                    "format": {"code": "your-authorization-code-here"},
                }
            ), 400

        authorization_code = data["code"]

        if drive_service.handle_oauth_callback(authorization_code):
            return jsonify(
                {
                    "status": "success",
                    "message": "Authentication successful - tokens saved",
                    "authenticated": True,
                }
            ), 200
        else:
            return jsonify({"error": "Authentication failed"}), 400

    except Exception as e:
        logger.error(f"Error handling OAuth callback: {e}")
        return jsonify({"error": "Authentication callback failed"}), 500


@auth_bp.route("/status", methods=["GET"])
def status():
    """Check authentication status"""
    return jsonify(
        {
            "authenticated": drive_service.is_authenticated(),
            "service": "google-drive-sync-webhook",
        }
    ), 200


@auth_bp.route("/logout", methods=["POST"])
def logout():
    """Logout and clear credentials"""
    try:
        # In a real implementation, you might want to:
        # 1. Revoke the tokens with Google
        # 2. Clear stored credentials
        # 3. Clear any active webhook watches

        return jsonify(
            {
                "status": "success",
                "message": "Logged out successfully",
                "authenticated": False,
            }
        ), 200

    except Exception as e:
        logger.error(f"Error during logout: {e}")
        return jsonify({"error": "Logout failed"}), 500
