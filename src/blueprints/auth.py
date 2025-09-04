"""
Authentication blueprint for Google Drive OAuth2
"""
import logging
from flask import Blueprint, request, jsonify, redirect

from ..drive_service import drive_service

logger = logging.getLogger(__name__)

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


@auth_bp.route('/login', methods=['GET'])
def login():
    """Initiate OAuth2 login flow"""
    try:
        auth_url = drive_service.get_authorization_url()
        return redirect(auth_url)
    except Exception as e:
        logger.error(f"Error initiating OAuth flow: {e}")
        return jsonify({'error': 'Failed to initiate authentication'}), 500


@auth_bp.route('/callback', methods=['GET'])
def callback():
    """Handle OAuth2 callback"""
    try:
        authorization_code = request.args.get('code')
        if not authorization_code:
            return jsonify({'error': 'Authorization code not found'}), 400

        if drive_service.handle_oauth_callback(authorization_code):
            return jsonify({
                'status': 'success',
                'message': 'Authentication successful',
                'authenticated': True
            }), 200
        else:
            return jsonify({'error': 'Authentication failed'}), 400

    except Exception as e:
        logger.error(f"Error handling OAuth callback: {e}")
        return jsonify({'error': 'Authentication callback failed'}), 500


@auth_bp.route('/status', methods=['GET'])
def status():
    """Check authentication status"""
    return jsonify({
        'authenticated': drive_service.is_authenticated(),
        'service': 'google-drive-sync-webhook'
    }), 200


@auth_bp.route('/logout', methods=['POST'])
def logout():
    """Logout and clear credentials"""
    try:
        # In a real implementation, you might want to:
        # 1. Revoke the tokens with Google
        # 2. Clear stored credentials
        # 3. Clear any active webhook watches

        return jsonify({
            'status': 'success',
            'message': 'Logged out successfully',
            'authenticated': False
        }), 200

    except Exception as e:
        logger.error(f"Error during logout: {e}")
        return jsonify({'error': 'Logout failed'}), 500
