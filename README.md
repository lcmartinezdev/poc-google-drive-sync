# Google Drive Sync - Webhook Service

A Flask-based webhook service for Google Drive synchronization using Cloud Run triggering mechanisms.

## Overview

This service implements webhook endpoints to handle Google Drive file change notifications and manual sync triggers. It's designed to be deployed on Google Cloud Run and can be triggered by various mechanisms.

## Features

- **Health Check Endpoint**: Monitor service status
- **Google Drive Webhook**: Receive file change notifications
- **Sync Trigger Webhook**: Manually trigger synchronization operations
- **Webhook Challenge**: URL ownership verification
- **Security**: Secret-based authentication for all webhook endpoints
- **Logging**: Comprehensive logging for monitoring and debugging

## API Endpoints

### Health Check
```
GET /
```
Returns the service status and version information.

### Google Drive Webhook
```
POST /webhook/drive
Content-Type: application/json
X-Webhook-Secret: your-secret-key
```

Receives Google Drive file change notifications. Expected payload:
```json
{
  "type": "file_created|file_modified|file_deleted",
  "fileId": "google-drive-file-id",
  "fileName": "example.pdf",
  "mimeType": "application/pdf",
  "modifiedTime": "2025-09-04T12:00:00.000Z"
}
```

### Sync Trigger Webhook
```
POST /webhook/sync-trigger
Content-Type: application/json
X-Webhook-Secret: your-secret-key
```

Manually triggers synchronization operations. Payload:
```json
{
  "sync_type": "full|incremental|specific"
}
```

### Webhook Challenge
```
GET /webhook/challenge?challenge=token
```

Used for webhook URL verification by external services.

## Environment Configuration

Create a `.env` file with the following variables:

```env
# Flask Configuration
PORT=8080
FLASK_ENV=development

# Security
WEBHOOK_SECRET=your-super-secret-webhook-key-change-this

# Google Drive API Configuration (to be added later)
# GOOGLE_DRIVE_CLIENT_ID=your-client-id
# GOOGLE_DRIVE_CLIENT_SECRET=your-client-secret
# GOOGLE_DRIVE_REFRESH_TOKEN=your-refresh-token

# Logging
LOG_LEVEL=INFO
```

## Local Development

1. **Install dependencies**:
   ```bash
   uv sync
   ```

2. **Set up environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Run the service**:
   ```bash
   uv run python main.py
   ```

4. **Test the endpoints**:
   ```bash
   uv run python test_webhooks.py
   ```

## Cloud Run Deployment

1. **Build and deploy using gcloud**:
   ```bash
   # Build the container
   gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/google-drive-sync-webhook
   
   # Deploy to Cloud Run
   gcloud run deploy google-drive-sync-webhook \
     --image gcr.io/YOUR_PROJECT_ID/google-drive-sync-webhook \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated \
     --set-env-vars WEBHOOK_SECRET=your-production-secret
   ```

2. **Or use Dockerfile directly**:
   ```bash
   docker build -t google-drive-sync-webhook .
   docker run -p 8080:8080 --env-file .env google-drive-sync-webhook
   ```

## Integration Patterns

### With Google Drive API
- Set up Google Drive Push Notifications to call `/webhook/drive`
- Use the Google Drive API to watch for file changes
- Configure domain verification for webhook endpoints

### With Cloud Scheduler
- Create scheduled jobs to call `/webhook/sync-trigger`
- Set up regular sync operations (hourly, daily, etc.)
- Use OIDC authentication for secure scheduled calls

### With Cloud Tasks
- Queue webhook processing for high-volume scenarios
- Implement retry logic for failed sync operations
- Handle rate limiting and backpressure

### With Pub/Sub
- Publish sync events to Pub/Sub topics
- Subscribe to file change events from other services
- Implement event-driven architecture patterns

## Security Considerations

1. **Webhook Secret**: Always use a strong, unique secret for webhook authentication
2. **HTTPS Only**: Deploy with HTTPS endpoints in production
3. **Rate Limiting**: Implement rate limiting for webhook endpoints
4. **Input Validation**: Validate all incoming webhook payloads
5. **Logging**: Log security events and failed authentication attempts

## Monitoring and Observability

- **Health Checks**: Use the `/` endpoint for service health monitoring
- **Logging**: All operations are logged with structured logging
- **Metrics**: Monitor webhook processing times and success rates
- **Alerting**: Set up alerts for failed webhook processing

## Development Roadmap

- [ ] Implement actual Google Drive API integration
- [ ] Add database storage for sync metadata
- [ ] Implement retry logic for failed operations
- [ ] Add metrics and monitoring endpoints
- [ ] Implement rate limiting and throttling
- [ ] Add comprehensive error handling
- [ ] Create deployment automation scripts

## Testing

Run the test suite:
```bash
# Start the service
uv run python main.py

# In another terminal, run tests
uv run python test_webhooks.py
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is part of a proof-of-concept and is for educational purposes.
