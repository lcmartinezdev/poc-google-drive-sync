# Google Drive Sync Webhook Service - AI Coding Guide

## Architecture Overview

This is a **Flask-based webhook service** designed for Google Cloud Run deployment that handles Google Drive synchronization through webhook notifications. The service follows a **modular blueprint architecture**:

- **Entry Point**: `main.py` - Configures logging and starts the Flask app
- **Application Factory**: `src/app.py` - Creates Flask app and registers blueprints
- **Blueprint Organization**: `src/blueprints/` - Modular route organization:
  - `main.py` - Health checks and basic endpoints
  - `auth.py` - Google OAuth2 authentication flow
  - `drive.py` - Google Drive API operations
  - `webhooks.py` - Webhook endpoints with secret validation
- **Service Layer**: `src/drive_service.py` - Google Drive API integration (singleton pattern)
- **Processing Layer**: `src/processors.py` - Business logic for handling Drive events (currently stub implementations)

## Key Patterns & Conventions

### Blueprint Architecture Pattern
Routes are organized into functional blueprints with URL prefixes:
```python
# src/app.py - Registration pattern
app.register_blueprint(main_bp)           # / (health checks)
app.register_blueprint(auth_bp)            # /auth/* (OAuth flow)
app.register_blueprint(drive_bp)           # /drive/* (API operations)
app.register_blueprint(webhook_bp)         # /webhook/* (webhooks)
```

### Webhook Authentication Pattern
All webhook endpoints use shared secret verification:
```python
# src/blueprints/webhooks.py - Standard pattern
def verify_webhook_secret():
    request_secret = request.headers.get('X-Webhook-Secret')
    if request_secret != WEBHOOK_SECRET:
        return False
    return True
```

### Google Drive Service Singleton
The `drive_service` module provides a singleton service instance:
```python
# src/drive_service.py - Access pattern
from ..drive_service import drive_service
if not drive_service.is_authenticated():
    return jsonify({'error': 'Not authenticated'}), 401
```

### Response Structure Convention
Successful responses follow this format:
```python
return jsonify({
    'status': 'success',
    'message': 'Operation completed',
    'processed': result_data  # or other relevant data
}), 200
```

### Environment Configuration
- Uses `python-dotenv` for local development
- All config centralized in `src/config.py`
- Default values provided for all environment variables
- Google Drive API credentials loaded from `credentials/tokens.json`
- Desktop application OAuth2 flow (no redirect URI needed)

## Development Workflow

### Package Management with UV
This project uses **UV instead of pip/poetry**:
- `uv sync --extra dev` - Install dependencies
- `uv run python main.py` - Run the service
- `uv run python -m pytest tests/` - Run tests

### Testing Pattern
Tests are integration-style using real HTTP requests:
- Service must be running on localhost:8080
- Tests in `tests/test_webhooks.py` use pytest with class-based organization
- Custom markers: `@pytest.mark.webhook`, `@pytest.mark.auth`, etc.

### Deployment Targets
- **Local**: Direct Python execution via `main.py`
- **Production**: Gunicorn WSGI server in Docker container
- **Cloud Run**: Multi-stage build with `python:3.13-slim` base

## Critical Integration Points

### Google Drive Webhook Payloads
Expected payload structures are documented in processors but not fully implemented:
- File changes: `type`, `fileId`, `fileName`, `mimeType`, `modifiedTime`
- Folder changes: `folderId`, `folderName`, `parentFolderId`, `affectedFileId`
- Sync triggers: `sync_type` (full|incremental|specific)

### Cloud Platform Integration
- **Cloud Run**: Uses PORT environment variable (default 8080)
- **Container**: Non-root user execution for security
- **GCP Deployment**: Ready for `gcloud builds submit` workflow

## Current Implementation Status

✅ **Google Drive API integration is working** - Core authentication and API access implemented:
- Desktop application OAuth2 authentication flow is complete and tested (`src/blueprints/auth.py`)
- Drive service singleton pattern with credential management working (`src/drive_service.py`)
- Webhook watch creation and file info endpoints implemented
- Authentication tokens are saved to `credentials/tokens.json` and auto-refresh
- Processors return mock data with `status: 'queued'` - ready for actual sync logic implementation
- Actual sync operations are TODO comments in processors (next development phase)

## Adding New Features

1. **New Webhook Endpoints**: Add to appropriate blueprint in `src/blueprints/` with authentication pattern
2. **Processing Logic**: Implement in `src/processors.py` with proper error handling
3. **Authentication Routes**: Add to `src/blueprints/auth.py` for OAuth flows
4. **Drive API Operations**: Add to `src/blueprints/drive.py` with service layer calls
5. **Configuration**: Add environment variables to `src/config.py`
6. **Tests**: Follow integration test pattern in `tests/test_webhooks.py`

## Essential Commands

```bash
# Development setup
uv sync --extra dev

# Run service locally
uv run python main.py

# Run tests (requires service running)
uv run python -m pytest tests/ -v

# Production build
docker build -t google-drive-sync-webhook .

# Deploy to GCP (requires PROJECT_ID env var)
make deploy-gcp
```
