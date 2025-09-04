# Google Cloud Platform Setup for Google Drive Sync Webhook

## Step 1: Create and Configure Google Cloud Project

### 1.1 Create a New GCP Project
```bash
# Install gcloud CLI if not already installed
# https://cloud.google.com/sdk/docs/install

# Create a new project
gcloud projects create poc-drive-sync --name="Google Drive Sync POC"

# Set as active project
gcloud config set project poc-drive-sync

# Enable billing (required for APIs)
# Go to: https://console.cloud.google.com/billing
```

### 1.2 Enable Required APIs
```bash
# Enable Google Drive API
gcloud services enable drive.googleapis.com

# Enable Cloud Run API (for deployment)
gcloud services enable run.googleapis.com

# Enable Cloud Build API (for container builds)
gcloud services enable cloudbuild.googleapis.com

# Enable Pub/Sub API (for webhook reliability)
gcloud services enable pubsub.googleapis.com
```

## Step 2: Create Service Account and Credentials

### 2.1 Create Service Account
```bash
# Create service account
gcloud iam service-accounts create drive-sync-webhook \
    --display-name="Google Drive Sync Webhook Service Account" \
    --description="Service account for Google Drive webhook notifications"

# Get the service account email
gcloud iam service-accounts list --filter="drive-sync-webhook"
```

### 2.2 Download Service Account Key
```bash
# Download JSON key file
gcloud iam service-accounts keys create credentials/service-account-key.json \
    --iam-account=drive-sync-webhook@poc-drive-sync.iam.gserviceaccount.com
```

### 2.3 Grant Necessary Permissions
```bash
# Grant Drive API access (this is done through OAuth2, not service account)
# Service account is mainly for GCP services, not user Drive access

# Grant Cloud Run permissions
gcloud projects add-iam-policy-binding poc-drive-sync \
    --member="serviceAccount:drive-sync-webhook@poc-drive-sync.iam.gserviceaccount.com" \
    --role="roles/run.invoker"
```

## Step 3: Set Up OAuth2 for Google Drive Access

### 3.1 Create OAuth2 Credentials
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Navigate to **APIs & Services > Credentials**
3. Click **Create Credentials > OAuth client ID**
4. Select **Desktop application**
5. Name it "Google Drive Sync Service"
6. Download the JSON file as `credentials/oauth2-credentials.json`

**Important**: Even though this is a "Desktop application", Google requires localhost redirect URIs instead of the deprecated out-of-band (OOB) flow. The service will automatically handle the localhost redirect internally.

**Why Desktop Application?**
- This is a backend service without a web interface for users
- Simpler authentication flow compared to web applications
- Better security model for server-to-server operations
- Uses localhost redirect instead of public domains

### 3.2 OAuth2 Scopes (No Configuration Needed)
**Important**: For Desktop applications, scopes are defined in the application code, not in the Google Cloud Console.

The required scopes are already configured in `src/drive_service.py`:
```python
SCOPES = [
    'https://www.googleapis.com/auth/drive.readonly',
    'https://www.googleapis.com/auth/drive.metadata.readonly',
    'https://www.googleapis.com/auth/drive.file'
]
```

**What each scope allows:**
- `drive.readonly` - Read access to all Drive files
- `drive.metadata.readonly` - Read access to file metadata
- `drive.file` - Full access to files created by the application

**Note**: Unlike Web applications, Desktop applications don't pre-configure scopes in the Google Cloud Console. The scopes are requested during the OAuth2 flow when users authorize the application.

## Step 4: Initial Authentication Setup

### 4.1 One-Time Authentication Process
**IMPORTANT**: Before running authentication, ensure you have:
1. Created OAuth2 Desktop application credentials (Step 3.1)
2. Downloaded the credentials JSON file to `credentials/oauth2-credentials.json`
3. Set the environment variables with your actual client ID and secret

```bash
# First, set up your environment variables with actual values
# Edit .env file or export them:
export GOOGLE_DRIVE_CLIENT_ID="your-actual-client-id.googleusercontent.com"
export GOOGLE_DRIVE_CLIENT_SECRET="your-actual-client-secret"

# Run the service locally for initial authentication
uv run python main.py

# In another terminal, trigger the authentication flow
curl -X POST http://localhost:8080/auth/setup

# The response will include an auth_url - visit it in your browser
# Google will automatically redirect to http://localhost:8080/auth/callback
# The authentication will complete automatically - no need to copy codes manually!
# You'll see a success message in your browser when complete.
```

### 4.2 Verify Authentication
```bash
# Check authentication status
curl http://localhost:8080/auth/status

# Should return: {"authenticated": true, "service": "google-drive-sync-webhook"}
```

### 4.3 Token Storage
- Tokens are automatically saved to `credentials/tokens.json`
- The service will automatically refresh tokens as needed
- Keep this file secure and include it in your deployment

## Step 5: Set Up Domain Verification (Required for Webhooks)

### 5.1 Verify Domain Ownership
1. Go to [Google Search Console](https://search.google.com/search-console/)
2. Add your domain property
3. Verify ownership using one of the methods:
   - HTML file upload
   - HTML meta tag
   - DNS record
   - Google Analytics
   - Google Tag Manager

### 5.2 Add Domain to Google Cloud Project
1. Go to **APIs & Services > Domain verification**
2. Add your verified domain
3. This allows your domain to receive webhook notifications

## Step 6: Configure Environment Variables

Create a `.env` file with the following variables:

```env
# Flask Configuration
FLASK_ENV=development
WEBHOOK_SECRET=your-super-secret-webhook-key-change-this
PORT=8080
LOG_LEVEL=INFO

# Google Drive API Configuration
GOOGLE_DRIVE_CLIENT_ID=your-oauth2-client-id
GOOGLE_DRIVE_CLIENT_SECRET=your-oauth2-client-secret

# Service Account (for GCP services)
GOOGLE_APPLICATION_CREDENTIALS=credentials/service-account-key.json

# Webhook Configuration
WEBHOOK_DOMAIN=your-domain.com
WEBHOOK_ENDPOINT=https://your-domain.com/webhook/drive

# Optional: Pub/Sub for webhook reliability
PUBSUB_TOPIC=drive-webhook-notifications
PUBSUB_SUBSCRIPTION=drive-webhook-processor
```

## Step 7: Test Locally

### 7.1 Initial Authentication
```bash
# Start your Flask app
uv run python main.py

# In another terminal, trigger initial authentication
curl -X POST http://localhost:8080/auth/setup
# Follow the URL and authorization process
```

### 7.2 Set Up HTTPS for Webhook Testing (Required!)

**Important**: Google Drive webhooks require HTTPS URLs. You have several options:

#### Option A: Use ngrok (Requires free account)
```bash
# 1. Sign up for free ngrok account: https://dashboard.ngrok.com/signup
# 2. Install your authtoken (get from ngrok dashboard):
ngrok config add-authtoken your-authtoken-here

# 3. Expose your local service with HTTPS:
ngrok http 8080

# 4. Copy the HTTPS URL (e.g., https://abc123.ngrok.io)
# 5. Update your environment variables:
export WEBHOOK_DOMAIN=abc123.ngrok.io
export WEBHOOK_ENDPOINT=https://abc123.ngrok.io/webhook/drive
```

#### Option B: Deploy to Cloud Run (Production ready)
```bash
# Follow Step 8 to deploy to Google Cloud Run
# This provides a permanent HTTPS URL
```

#### Option C: Use a different tunnel service
```bash
# Alternative: Use serveo (no signup required)
ssh -R 80:localhost:8080 serveo.net
# This will give you an HTTPS URL like https://xyz.serveo.net
```

### 7.3 Update Webhook URLs
Use the ngrok URL (e.g., `https://abc123.ngrok.io`) as your webhook endpoint during testing.

### 7.4 Test Authentication Status
```bash
# Check authentication status
curl http://localhost:8080/auth/status
```

### 7.5 Set Up Drive Watch
1. Use the Google Drive API to create a watch request
2. Point to your ngrok webhook URL
3. Test file changes in Google Drive

## Step 8: Deploy to Cloud Run

### 8.1 Prepare Credentials for Deployment
```bash
# Ensure your tokens.json file is included in the container
# Add to your Dockerfile if not already present:
# COPY credentials/tokens.json /app/credentials/tokens.json
```

### 8.2 Build and Deploy
```bash
# Build container
make docker-build

# Tag for GCP
docker tag google-drive-sync-webhook gcr.io/poc-drive-sync/google-drive-sync-webhook

# Push to Container Registry
docker push gcr.io/poc-drive-sync/google-drive-sync-webhook

# Deploy to Cloud Run
gcloud run deploy google-drive-sync-webhook \
    --image gcr.io/poc-drive-sync/google-drive-sync-webhook \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated \
    --set-env-vars WEBHOOK_SECRET=your-secret,GOOGLE_DRIVE_CLIENT_ID=your-client-id
```

## Security Considerations

1. **Webhook Secret**: Use a strong, randomly generated secret
2. **HTTPS Only**: Never use HTTP for webhook endpoints in production
3. **Domain Verification**: Required for Google Drive webhooks
4. **Rate Limiting**: Implement rate limiting for webhook endpoints
5. **Token Storage**: Securely store and refresh OAuth2 tokens
6. **Validation**: Always validate webhook payloads

## Troubleshooting

### Common Issues:

#### 1. "Error 400: invalid_request" - OOB flow blocked
**Cause**: Google has deprecated the out-of-band (OOB) OAuth2 flow

**Solution**: This is already fixed in the current implementation using localhost redirect. If you see this error:
- Ensure you're using the latest code
- The service now uses `http://localhost:8080` redirect instead of `urn:ietf:wg:oauth:2.0:oob`

#### 2. "Error 401: invalid_client" or "OAuth client was not found"
**Cause**: Missing or incorrect OAuth2 client credentials

**Solution**:
```bash
# Check if your .env file has the correct values:
cat .env | grep GOOGLE_DRIVE

# Should show:
# GOOGLE_DRIVE_CLIENT_ID=your-actual-client-id.googleusercontent.com
# GOOGLE_DRIVE_CLIENT_SECRET=your-actual-client-secret

# If missing, add them to .env file:
echo "GOOGLE_DRIVE_CLIENT_ID=your-client-id-here" >> .env
echo "GOOGLE_DRIVE_CLIENT_SECRET=your-client-secret-here" >> .env

# Restart the service after updating .env
```

**Verify your OAuth2 setup**:
1. Go to [Google Cloud Console > APIs & Services > Credentials](https://console.cloud.google.com/apis/credentials)
2. Find your "Desktop application" OAuth 2.0 Client
3. Copy the Client ID and Client secret
4. Ensure they match your .env file values

#### 2. Domain not verified
**Issue**: Webhooks will fail
**Solution**: Complete Step 5 (Domain Verification)

#### 3. "WebHook callback must be HTTPS" error
**Cause**: Google Drive webhooks require HTTPS URLs, not HTTP localhost

**Solution**: Use one of these methods:
```bash
# Method 1: Use ngrok (requires free account)
ngrok config add-authtoken your-token
ngrok http 8080
# Use the https:// URL from ngrok output

# Method 2: Use serveo (no signup)
ssh -R 80:localhost:8080 serveo.net
# Use the https:// URL from serveo output

# Method 3: Deploy to Cloud Run (production)
# Follow Step 8 deployment instructions
```

**Update your webhook endpoint**:
```bash
# Update environment variables with your HTTPS URL:
export WEBHOOK_ENDPOINT=https://your-tunnel-url.com/webhook/drive
# Restart the service after updating
```

#### 4. Invalid OAuth2 setup
**Issue**: Check redirect URIs
**Solution**: Ensure you selected "Desktop application" (not Web application)

#### 4. Missing scopes
**Issue**: Ensure proper Drive API permissions
**Solution**: Scopes are defined in code, no action needed

#### 5. Network issues
**Issue**: Use ngrok for local testing
**Solution**: Follow Step 7.2

#### 6. Token expiration
**Issue**: Implement proper token refresh logic
**Solution**: Tokens auto-refresh, ensure `credentials/tokens.json` is writable
