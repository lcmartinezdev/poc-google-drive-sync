# Google Drive Sync Webhook Service - AI Coding Guide

## Architecture Overview

This is a **Flask-based webhook service** designed for Google Cloud Run deployment that handles Google Drive synchronization through webhook notifications. The service follows a **three-layer pattern**:

- **Entry Point**: `main.py` - Configures logging and starts the Flask app
- **Application Layer**: `src/app.py` - Defines webhook routes with secret-based authentication
- **Processing Layer**: `src/processors.py` - Contains business logic for handling Drive events (currently stub implementations)

## Key Patterns & Conventions

### Webhook Authentication Pattern
All webhook endpoints require `X-Webhook-Secret` header validation:
```python
request_secret = request.headers.get('X-Webhook-Secret')
if request_secret != WEBHOOK_SECRET:
    return jsonify({'error': 'Unauthorized'}), 401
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
- Google Drive API credentials prepared but not yet implemented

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

⚠️ **This is a POC** - Core Google Drive API integration is not implemented:
- Processors return mock data with `status: 'queued'`
- Actual sync operations are TODO comments
- Authentication with Google Drive API is prepared but not connected

## Adding New Features

1. **New Webhook Endpoints**: Add to `src/app.py` with authentication pattern
2. **Processing Logic**: Implement in `src/processors.py` with proper error handling
3. **Configuration**: Add environment variables to `src/config.py`
4. **Tests**: Follow integration test pattern in `tests/test_webhooks.py`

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
