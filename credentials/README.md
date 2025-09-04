# Credentials Directory

This directory contains sensitive credential files for Google Cloud Platform and Google Drive API access.

## Files (add these after following GCP_SETUP.md):

- `service-account-key.json` - Service account credentials for GCP services
- `oauth2-credentials.json` - OAuth2 client credentials for Drive API
- `tokens.json` - Stored OAuth2 tokens (auto-generated)

## Security Note:

⚠️ **NEVER commit these files to version control!**

These files contain sensitive information and should be:
1. Added to `.gitignore`
2. Stored securely in production environments
3. Backed up safely for disaster recovery
