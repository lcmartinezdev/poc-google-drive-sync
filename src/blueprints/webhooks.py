"""
Webhook endpoints blueprint
"""

import json
import logging
from flask import Blueprint, request, jsonify

from ..config import WEBHOOK_SECRET
from ..processors import process_drive_change, process_folder_change, trigger_sync

logger = logging.getLogger(__name__)

webhook_bp = Blueprint("webhook", __name__, url_prefix="/webhook")


def verify_webhook_secret():
    """Verify webhook secret from request headers"""
    # For Google Drive webhooks, check the X-Goog-Channel-Token header
    google_token = request.headers.get("X-Goog-Channel-Token")
    if google_token == "optional-verification-token":
        return True

    # Fallback to standard webhook secret for other services
    request_secret = request.headers.get("X-Webhook-Secret")
    if request_secret == WEBHOOK_SECRET:
        return True

    logger.warning(f"Unauthorized webhook request from {request.remote_addr}")
    logger.warning(f"Expected token: optional-verification-token, got: {google_token}")
    return False


@webhook_bp.route("/drive", methods=["POST"])
def drive_webhook():
    """
    Google Drive webhook endpoint for file change notifications
    """
    try:
        # Verify the webhook secret
        if not verify_webhook_secret():
            return jsonify({"error": "Unauthorized"}), 401

        # Google Drive webhooks send notification data in headers, not JSON body
        webhook_data = {
            "channel_id": request.headers.get("X-Goog-Channel-Id"),
            "resource_id": request.headers.get("X-Goog-Resource-Id"),
            "resource_state": request.headers.get("X-Goog-Resource-State"),
            "resource_uri": request.headers.get("X-Goog-Resource-Uri"),
            "message_number": request.headers.get("X-Goog-Message-Number"),
            "expiration": request.headers.get("X-Goog-Channel-Expiration"),
            "token": request.headers.get("X-Goog-Channel-Token"),
        }

        logger.info(f"Received Drive webhook: {json.dumps(webhook_data, indent=2)}")

        # Process the webhook data
        result = process_drive_change(webhook_data)

        return jsonify(
            {
                "status": "success",
                "message": "Webhook processed successfully",
                "processed": result,
            }
        ), 200

    except Exception as e:
        logger.error(f"Error processing webhook: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500


@webhook_bp.route("/folder", methods=["POST"])
def folder_webhook():
    """
    Google Drive folder webhook endpoint for folder change notifications
    """
    try:
        # Verify the webhook secret
        if not verify_webhook_secret():
            return jsonify({"error": "Unauthorized"}), 401

        # Get the webhook payload
        data = request.get_json()
        if not data:
            logger.error("No JSON data received in folder webhook")
            return jsonify({"error": "No JSON data received"}), 400

        logger.info(f"Received folder webhook: {json.dumps(data, indent=2)}")

        # Process the folder webhook data
        result = process_folder_change(data)

        return jsonify(
            {
                "status": "success",
                "message": "Folder webhook processed successfully",
                "processed": result,
            }
        ), 200

    except Exception as e:
        logger.error(f"Error processing folder webhook: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500


@webhook_bp.route("/sync-trigger", methods=["POST"])
def sync_trigger():
    """
    Manual sync trigger webhook endpoint
    """
    try:
        # Verify the webhook secret
        if not verify_webhook_secret():
            return jsonify({"error": "Unauthorized"}), 401

        data = request.get_json() or {}
        sync_type = data.get("sync_type", "full")

        logger.info(f"Manual sync triggered: type={sync_type}")

        # Trigger sync operation
        result = trigger_sync(sync_type)

        return jsonify(
            {
                "status": "success",
                "message": f"Sync triggered successfully: {sync_type}",
                "sync_id": result.get("sync_id"),
                "estimated_duration": result.get("estimated_duration"),
            }
        ), 200

    except Exception as e:
        logger.error(f"Error triggering sync: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500


@webhook_bp.route("/challenge", methods=["GET"])
def challenge():
    """
    Webhook verification endpoint for URL ownership verification
    """
    challenge_token = request.args.get("challenge")
    if challenge_token:
        logger.info(f"Webhook challenge received: {challenge_token}")
        return challenge_token, 200
    else:
        return jsonify({"error": "No challenge parameter provided"}), 400
