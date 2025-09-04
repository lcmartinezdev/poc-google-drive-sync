"""
Flask application and webhook routes
"""
import json
import logging
from flask import Flask, request, jsonify, redirect

from .config import WEBHOOK_SECRET, APP_VERSION, APP_NAME
from .processors import process_drive_change, process_folder_change, trigger_sync
from .drive_service import drive_service

logger = logging.getLogger(__name__)

def create_app():
    """Create and configure the Flask application"""
    app = Flask(__name__)
    app.secret_key = WEBHOOK_SECRET  # Used for session management
    
    @app.route('/', methods=['GET'])
    def health_check():
        """Health check endpoint for Cloud Run"""
        auth_status = "authenticated" if drive_service.is_authenticated() else "not authenticated"
        return jsonify({
            'status': 'healthy',
            'service': APP_NAME,
            'version': APP_VERSION,
            'drive_auth_status': auth_status
        }), 200

    @app.route('/auth/login', methods=['GET'])
    def auth_login():
        """Initiate OAuth2 login flow"""
        try:
            auth_url = drive_service.get_authorization_url()
            return redirect(auth_url)
        except Exception as e:
            logger.error(f"Error initiating OAuth flow: {e}")
            return jsonify({'error': 'Failed to initiate authentication'}), 500

    @app.route('/auth/callback', methods=['GET'])
    def auth_callback():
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

    @app.route('/auth/status', methods=['GET'])
    def auth_status():
        """Check authentication status"""
        return jsonify({
            'authenticated': drive_service.is_authenticated(),
            'service': APP_NAME
        }), 200

    @app.route('/drive/setup-watch', methods=['POST'])
    def setup_drive_watch():
        """Set up Google Drive webhook watch"""
        try:
            if not drive_service.is_authenticated():
                return jsonify({
                    'error': 'Not authenticated with Google Drive',
                    'auth_url': '/auth/login'
                }), 401
            
            data = request.get_json() or {}
            folder_id = data.get('folder_id')  # Optional: watch specific folder
            
            result = drive_service.create_webhook_watch(folder_id)
            if result:
                return jsonify({
                    'status': 'success',
                    'message': 'Webhook watch created successfully',
                    'watch_info': result
                }), 200
            else:
                return jsonify({'error': 'Failed to create webhook watch'}), 500
                
        except Exception as e:
            logger.error(f"Error setting up webhook watch: {e}")
            return jsonify({'error': 'Failed to set up webhook watch'}), 500

    @app.route('/drive/file/<file_id>', methods=['GET'])
    def get_file_info(file_id):
        """Get information about a specific Drive file"""
        try:
            if not drive_service.is_authenticated():
                return jsonify({'error': 'Not authenticated with Google Drive'}), 401
            
            file_info = drive_service.get_file_info(file_id)
            if file_info:
                return jsonify({
                    'status': 'success',
                    'file_info': file_info
                }), 200
            else:
                return jsonify({'error': 'File not found or access denied'}), 404
                
        except Exception as e:
            logger.error(f"Error getting file info: {e}")
            return jsonify({'error': 'Failed to get file information'}), 500

    @app.route('/webhook/drive', methods=['POST'])
    def drive_webhook():
        """
        Google Drive webhook endpoint for file change notifications
        """
        try:
            # Verify the webhook secret
            request_secret = request.headers.get('X-Webhook-Secret')
            if request_secret != WEBHOOK_SECRET:
                logger.warning(f"Unauthorized webhook request from {request.remote_addr}")
                return jsonify({'error': 'Unauthorized'}), 401

            # Get the webhook payload
            data = request.get_json()
            if not data:
                logger.error("No JSON data received in webhook")
                return jsonify({'error': 'No JSON data received'}), 400

            logger.info(f"Received Drive webhook: {json.dumps(data, indent=2)}")

            # Process the webhook data
            result = process_drive_change(data)

            return jsonify({
                'status': 'success',
                'message': 'Webhook processed successfully',
                'processed': result
            }), 200

        except Exception as e:
            logger.error(f"Error processing webhook: {str(e)}")
            return jsonify({'error': 'Internal server error'}), 500

    @app.route('/webhook/sync-trigger', methods=['POST'])
    def sync_trigger_webhook():
        """
        Manual sync trigger webhook endpoint
        """
        try:
            # Verify the webhook secret
            request_secret = request.headers.get('X-Webhook-Secret')
            if request_secret != WEBHOOK_SECRET:
                logger.warning(f"Unauthorized sync trigger request from {request.remote_addr}")
                return jsonify({'error': 'Unauthorized'}), 401

            data = request.get_json() or {}
            sync_type = data.get('sync_type', 'full')

            logger.info(f"Manual sync triggered: type={sync_type}")

            # Trigger sync operation
            result = trigger_sync(sync_type)

            return jsonify({
                'status': 'success',
                'message': f'Sync triggered successfully: {sync_type}',
                'sync_id': result.get('sync_id'),
                'estimated_duration': result.get('estimated_duration')
            }), 200

        except Exception as e:
            logger.error(f"Error triggering sync: {str(e)}")
            return jsonify({'error': 'Internal server error'}), 500

    @app.route('/webhook/folder', methods=['POST'])
    def folder_webhook():
        """
        Google Drive folder webhook endpoint for folder change notifications
        """
        try:
            # Verify the webhook secret
            request_secret = request.headers.get('X-Webhook-Secret')
            if request_secret != WEBHOOK_SECRET:
                logger.warning(f"Unauthorized folder webhook request from {request.remote_addr}")
                return jsonify({'error': 'Unauthorized'}), 401

            # Get the webhook payload
            data = request.get_json()
            if not data:
                logger.error("No JSON data received in folder webhook")
                return jsonify({'error': 'No JSON data received'}), 400

            logger.info(f"Received folder webhook: {json.dumps(data, indent=2)}")

            # Process the folder webhook data
            result = process_folder_change(data)

            return jsonify({
                'status': 'success',
                'message': 'Folder webhook processed successfully',
                'processed': result
            }), 200

        except Exception as e:
            logger.error(f"Error processing folder webhook: {str(e)}")
            return jsonify({'error': 'Internal server error'}), 500

    @app.route('/webhook/challenge', methods=['GET'])
    def webhook_challenge():
        """
        Webhook verification endpoint for URL ownership verification
        """
        challenge = request.args.get('challenge')
        if challenge:
            logger.info(f"Webhook challenge received: {challenge}")
            return challenge, 200
        else:
            return jsonify({'error': 'No challenge parameter provided'}), 400
    
    return app
