# Local Testing Guide for Google Drive Webhook Integration

## Quick Start

### 1. Initial Setup
```bash
# Run the setup script
./setup.sh

# Copy and edit environment variables
cp .env.example .env
# Edit .env with your Google API credentials
```

### 2. Get Google API Credentials

#### A. Create OAuth2 Credentials
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable Google Drive API:
   ```bash
   gcloud services enable drive.googleapis.com
   ```
4. Go to **APIs & Services > Credentials**
5. Click **Create Credentials > OAuth client ID**
6. Select **Web application**
7. Add authorized redirect URIs:
   - `http://localhost:8080/auth/callback`
   - `https://your-ngrok-url.ngrok.io/auth/callback` (add this later)

#### B. Download Credentials
1. Download the JSON file
2. Copy `client_id` and `client_secret` to your `.env` file

### 3. Start Local Development

#### Terminal 1: Start the Flask App
```bash
# Start the development server
make run

# Or directly with uv
uv run python main.py
```

#### Terminal 2: Expose with ngrok (for webhook testing)
```bash
# Install ngrok if needed
brew install ngrok

# Expose local server
ngrok http 8080

# Note the HTTPS URL (e.g., https://abc123.ngrok.io)
```

### 4. Test Authentication Flow

#### A. Check Service Status
```bash
curl http://localhost:8080/
```

#### B. Authenticate with Google Drive
1. Visit: `http://localhost:8080/auth/login`
2. Complete Google OAuth flow
3. You should be redirected back with success message

#### C. Check Authentication Status
```bash
curl http://localhost:8080/auth/status
```

### 5. Set Up Webhook Watch

#### A. Update .env with ngrok URL
```env
# Update these in your .env file
WEBHOOK_DOMAIN=abc123.ngrok.io
WEBHOOK_ENDPOINT=https://abc123.ngrok.io/webhook/drive
```

#### B. Restart the App
```bash
# Stop and restart the Flask app to pick up new environment variables
^C
make run
```

#### C. Create Webhook Watch
```bash
# Set up webhook for all Drive changes
curl -X POST http://localhost:8080/drive/setup-watch \
  -H "Content-Type: application/json" \
  -d '{}'

# Or watch a specific folder
curl -X POST http://localhost:8080/drive/setup-watch \
  -H "Content-Type: application/json" \
  -d '{"folder_id": "your-folder-id"}'
```

### 6. Test Webhook Notifications

#### A. Create/Modify Files in Google Drive
1. Go to [Google Drive](https://drive.google.com)
2. Create a new file or edit an existing one
3. Watch your Flask app logs for incoming webhooks

#### B. Test Webhook Endpoint Directly
```bash
# Test the webhook endpoint
curl -X POST https://abc123.ngrok.io/webhook/drive \
  -H "Content-Type: application/json" \
  -H "X-Webhook-Secret: your-super-secret-webhook-key-change-this" \
  -d '{
    "type": "file_modified",
    "fileId": "test123",
    "fileName": "test.txt"
  }'
```

### 7. Common Testing Scenarios

#### A. File Operations
```bash
# Get file info
curl http://localhost:8080/drive/file/FILE_ID

# Test different webhook types
curl -X POST http://localhost:8080/webhook/drive \
  -H "Content-Type: application/json" \
  -H "X-Webhook-Secret: your-secret" \
  -d '{"type": "file_created", "fileId": "new123", "fileName": "new.docx"}'
```

#### B. Folder Operations
```bash
# Test folder webhook
curl -X POST http://localhost:8080/webhook/folder \
  -H "Content-Type: application/json" \
  -H "X-Webhook-Secret: your-secret" \
  -d '{
    "type": "folder_created",
    "folderId": "folder123",
    "folderName": "New Folder"
  }'
```

#### C. Sync Triggers
```bash
# Test sync triggers
curl -X POST http://localhost:8080/webhook/sync-trigger \
  -H "Content-Type: application/json" \
  -H "X-Webhook-Secret: your-secret" \
  -d '{"sync_type": "incremental"}'
```

### 8. Run Tests

```bash
# Start the app first (if not running)
make run

# In another terminal, run tests
make test
```

## Troubleshooting

### Common Issues

#### 1. Authentication Errors
```bash
# Check if credentials are properly set
ls -la credentials/
cat .env | grep GOOGLE_DRIVE

# Check authentication status
curl http://localhost:8080/auth/status
```

#### 2. Webhook Not Receiving
- Verify ngrok is running and URL is correct
- Check Google Cloud Console for domain verification
- Ensure webhook secret matches
- Check Flask app logs for incoming requests

#### 3. Permission Errors
- Verify OAuth2 scopes include Drive access
- Check service account permissions in GCP
- Ensure proper redirect URIs are configured

#### 4. Domain Verification Required
For production webhooks, Google requires domain verification:
1. Go to [Google Search Console](https://search.google.com/search-console/)
2. Add and verify your domain
3. Add domain to your GCP project

### Debug Commands

```bash
# Check environment variables
env | grep GOOGLE

# Test ngrok connectivity
curl https://your-ngrok-url.ngrok.io/

# View Flask logs in detail
FLASK_ENV=development LOG_LEVEL=DEBUG make run

# Test authentication flow step by step
curl -v http://localhost:8080/auth/login
```

### Useful Development Tips

1. **Use ngrok's web interface**: Visit `http://127.0.0.1:4040` to see all HTTP requests
2. **Monitor Google Drive API quota**: Check usage in Google Cloud Console
3. **Test with different file types**: Google Drive handles various MIME types
4. **Use webhook verification**: Implement proper verification for production

## Production Deployment

When ready for production:

1. **Deploy to Cloud Run**:
   ```bash
   make deploy-gcp
   ```

2. **Update webhook URLs** to use your production domain

3. **Set up proper domain verification**

4. **Configure environment variables** in Cloud Run

5. **Set up monitoring and logging**
