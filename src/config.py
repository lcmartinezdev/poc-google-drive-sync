"""
Configuration module for Google Drive Sync Webhook Service
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configuration
WEBHOOK_SECRET = os.getenv('WEBHOOK_SECRET', 'your-secret-key-here')
PORT = int(os.getenv('PORT', 8080))
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

# Google Drive API Configuration (to be added later)
GOOGLE_DRIVE_CLIENT_ID = os.getenv('GOOGLE_DRIVE_CLIENT_ID')
GOOGLE_DRIVE_CLIENT_SECRET = os.getenv('GOOGLE_DRIVE_CLIENT_SECRET')
GOOGLE_DRIVE_REDIRECT_URI = os.getenv('GOOGLE_DRIVE_REDIRECT_URI', 'http://localhost:8080/auth/callback')

# Webhook Configuration
WEBHOOK_DOMAIN = os.getenv('WEBHOOK_DOMAIN', 'localhost:8080')
WEBHOOK_ENDPOINT = os.getenv('WEBHOOK_ENDPOINT', 'http://localhost:8080/webhook/drive')

# App Configuration
APP_VERSION = "0.1.0"
APP_NAME = "google-drive-sync-webhook"
