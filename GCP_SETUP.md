# Google Cloud Platform Setup for Google Drive Sync Webhook

## Step 1: Create and Configure Google Cloud Project

### 1.1 Create a New GCP Project
```bash
# Install gcloud CLI if not already installed
# https://cloud.google.com/sdk/docs/install

# Create a new project
gcloud projects create poc-google-drive-sync --name="Google Drive Sync POC"

# Set as active project
gcloud config set project poc-google-drive-sync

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
    --iam-account=drive-sync-webhook@poc-google-drive-sync.iam.gserviceaccount.com
```

### 2.3 Grant Necessary Permissions
```bash
# Grant Drive API access (this is done through OAuth2, not service account)
# Service account is mainly for GCP services, not user Drive access

# Grant Cloud Run permissions
gcloud projects add-iam-policy-binding poc-google-drive-sync \
    --member="serviceAccount:drive-sync-webhook@poc-google-drive-sync.iam.gserviceaccount.com" \
    --role="roles/run.invoker"
```

## Step 3: Set Up OAuth2 for Google Drive Access

### 3.1 Create OAuth2 Credentials
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Navigate to **APIs & Services > Credentials**
3. Click **Create Credentials > OAuth client ID**
4. Select **Web application**
5. Add authorized redirect URIs:
   - `http://localhost:8080/auth/callback` (for local testing)
   - `https://your-app-url.com/auth/callback` (for production)
6. Download the JSON file as `credentials/oauth2-credentials.json`

### 3.2 Configure OAuth2 Scopes
Required scopes for Drive webhooks:
- `https://www.googleapis.com/auth/drive.readonly`
- `https://www.googleapis.com/auth/drive.metadata.readonly`
- `https://www.googleapis.com/auth/drive.file`

## Step 4: Set Up Domain Verification (Required for Webhooks)

### 4.1 Verify Domain Ownership
1. Go to [Google Search Console](https://search.google.com/search-console/)
2. Add your domain property
3. Verify ownership using one of the methods:
   - HTML file upload
   - HTML meta tag
   - DNS record
   - Google Analytics
   - Google Tag Manager

### 4.2 Add Domain to Google Cloud Project
1. Go to **APIs & Services > Domain verification**
2. Add your verified domain
3. This allows your domain to receive webhook notifications

## Step 5: Configure Environment Variables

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
GOOGLE_DRIVE_REDIRECT_URI=http://localhost:8080/auth/callback

# Service Account (for GCP services)
GOOGLE_APPLICATION_CREDENTIALS=credentials/service-account-key.json

# Webhook Configuration
WEBHOOK_DOMAIN=your-domain.com
WEBHOOK_ENDPOINT=https://your-domain.com/webhook/drive

# Optional: Pub/Sub for webhook reliability
PUBSUB_TOPIC=drive-webhook-notifications
PUBSUB_SUBSCRIPTION=drive-webhook-processor
```

## Step 6: Test Locally

### 6.1 Install ngrok for Local Testing
```bash
# Install ngrok to expose local server
brew install ngrok  # On macOS
# or download from https://ngrok.com/

# Start your Flask app
make run

# In another terminal, expose it publicly
ngrok http 8080
```

### 6.2 Update Webhook URLs
Use the ngrok URL (e.g., `https://abc123.ngrok.io`) as your webhook endpoint during testing.

### 6.3 Test Authentication Flow
1. Visit `http://localhost:8080/auth/login`
2. Complete OAuth2 flow
3. Verify you receive access tokens

### 6.4 Set Up Drive Watch
1. Use the Google Drive API to create a watch request
2. Point to your ngrok webhook URL
3. Test file changes in Google Drive

## Step 7: Deploy to Cloud Run

### 7.1 Build and Deploy
```bash
# Build container
make docker-build

# Tag for GCP
docker tag google-drive-sync-webhook gcr.io/poc-google-drive-sync/google-drive-sync-webhook

# Push to Container Registry
docker push gcr.io/poc-google-drive-sync/google-drive-sync-webhook

# Deploy to Cloud Run
gcloud run deploy google-drive-sync-webhook \
    --image gcr.io/poc-google-drive-sync/google-drive-sync-webhook \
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
1. **Domain not verified**: Webhooks will fail
2. **Invalid OAuth2 setup**: Check redirect URIs
3. **Missing scopes**: Ensure proper Drive API permissions
4. **Network issues**: Use ngrok for local testing
5. **Token expiration**: Implement proper token refresh logic
