"""
Google Drive API blueprint
"""

import logging
from flask import Blueprint, request, jsonify

from ..drive_service import drive_service

logger = logging.getLogger(__name__)

drive_bp = Blueprint("drive", __name__, url_prefix="/drive")


@drive_bp.route("/setup-watch", methods=["POST"])
def setup_watch():
    """Set up Google Drive webhook watch"""
    try:
        if not drive_service.is_authenticated():
            return jsonify(
                {
                    "error": "Not authenticated with Google Drive",
                    "auth_url": "/auth/login",
                }
            ), 401

        data = request.get_json() or {}
        folder_id = data.get("folder_id")  # Optional: watch specific folder

        result = drive_service.create_webhook_watch(folder_id)
        if result:
            return jsonify(
                {
                    "status": "success",
                    "message": "Webhook watch created successfully",
                    "watch_info": result,
                }
            ), 200
        else:
            return jsonify({"error": "Failed to create webhook watch"}), 500

    except Exception as e:
        logger.error(f"Error setting up webhook watch: {e}")
        return jsonify({"error": "Failed to set up webhook watch"}), 500


@drive_bp.route("/file/<file_id>", methods=["GET"])
def get_file_info(file_id):
    """Get information about a specific Drive file"""
    try:
        if not drive_service.is_authenticated():
            return jsonify({"error": "Not authenticated with Google Drive"}), 401

        file_info = drive_service.get_file_info(file_id)
        if file_info:
            return jsonify({"status": "success", "file_info": file_info}), 200
        else:
            return jsonify({"error": "File not found or access denied"}), 404

    except Exception as e:
        logger.error(f"Error getting file info: {e}")
        return jsonify({"error": "Failed to get file information"}), 500


@drive_bp.route("/changes", methods=["GET"])
def list_changes():
    """List recent changes in Google Drive"""
    try:
        if not drive_service.is_authenticated():
            return jsonify({"error": "Not authenticated with Google Drive"}), 401

        page_token = request.args.get("pageToken")
        changes = drive_service.list_recent_changes(page_token)

        if changes:
            return jsonify({"status": "success", "changes": changes}), 200
        else:
            return jsonify({"error": "Failed to retrieve changes"}), 500

    except Exception as e:
        logger.error(f"Error listing changes: {e}")
        return jsonify({"error": "Failed to list changes"}), 500


@drive_bp.route("/stop-watch", methods=["POST"])
def stop_watch():
    """Stop a Google Drive webhook watch"""
    try:
        if not drive_service.is_authenticated():
            return jsonify({"error": "Not authenticated with Google Drive"}), 401

        data = request.get_json()
        if not data or not data.get("channel_id") or not data.get("resource_id"):
            return jsonify(
                {"error": "Missing required fields: channel_id and resource_id"}
            ), 400

        success = drive_service.stop_webhook_watch(
            data["channel_id"], data["resource_id"]
        )

        if success:
            return jsonify(
                {"status": "success", "message": "Webhook watch stopped successfully"}
            ), 200
        else:
            return jsonify({"error": "Failed to stop webhook watch"}), 500

    except Exception as e:
        logger.error(f"Error stopping webhook watch: {e}")
        return jsonify({"error": "Failed to stop webhook watch"}), 500


@drive_bp.route("/folders", methods=["GET"])
def list_folders():
    """List folders in Google Drive to help find folder IDs"""
    try:
        if not drive_service.is_authenticated():
            return jsonify({"error": "Not authenticated with Google Drive"}), 401

        folders = drive_service.list_folders()
        if folders is not None:
            return jsonify(
                {
                    "status": "success",
                    "folders": folders,
                    "message": f"Found {len(folders)} folders",
                }
            ), 200
        else:
            return jsonify({"error": "Failed to retrieve folders"}), 500

    except Exception as e:
        logger.error(f"Error listing folders: {e}")
        return jsonify({"error": "Failed to list folders"}), 500
