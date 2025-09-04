"""
Flask application and webhook routes
"""
import json
import logging
from flask import Flask, request, jsonify

from .config import WEBHOOK_SECRET, APP_VERSION, APP_NAME
from .processors import process_drive_change, process_folder_change, trigger_sync

logger = logging.getLogger(__name__)

def create_app():
    """Create and configure the Flask application"""
    app = Flask(__name__)
    
    @app.route('/', methods=['GET'])
    def health_check():
        """Health check endpoint for Cloud Run"""
        return jsonify({
            'status': 'healthy',
            'service': APP_NAME,
            'version': APP_VERSION
        }), 200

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
