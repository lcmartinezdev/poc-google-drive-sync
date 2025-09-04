"""
Main application blueprint for health checks and basic endpoints
"""

import logging
from flask import Blueprint, jsonify

from ..config import APP_VERSION, APP_NAME
from ..drive_service import drive_service

logger = logging.getLogger(__name__)

main_bp = Blueprint("main", __name__)


@main_bp.route("/", methods=["GET"])
def health_check():
    """Health check endpoint for Cloud Run"""
    auth_status = (
        "authenticated" if drive_service.is_authenticated() else "not authenticated"
    )
    return jsonify(
        {
            "status": "healthy",
            "service": APP_NAME,
            "version": APP_VERSION,
            "drive_auth_status": auth_status,
        }
    ), 200


@main_bp.route("/health", methods=["GET"])
def detailed_health():
    """Detailed health check with more information"""
    try:
        health_info = {
            "status": "healthy",
            "service": APP_NAME,
            "version": APP_VERSION,
            "drive_auth_status": drive_service.is_authenticated(),
            "endpoints": {
                "auth": "/auth/*",
                "drive": "/drive/*",
                "webhooks": "/webhook/*",
            },
        }
        return jsonify(health_info), 200
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return jsonify({"status": "unhealthy", "error": str(e)}), 500


@main_bp.route("/info", methods=["GET"])
def app_info():
    """Application information endpoint"""
    return jsonify(
        {
            "service": APP_NAME,
            "version": APP_VERSION,
            "description": "Google Drive synchronization webhook service",
            "author": "POC Development Team",
            "endpoints": {
                "health": "/ or /health",
                "authentication": "/auth/login, /auth/callback, /auth/status",
                "drive_api": "/drive/setup-watch, /drive/file/<id>, /drive/changes",
                "webhooks": "/webhook/drive, /webhook/folder, /webhook/sync-trigger",
            },
        }
    ), 200
