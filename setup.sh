#!/bin/bash
# Quick setup script for Google Drive Sync Webhook

set -e  # Exit on any error

echo "🚀 Google Drive Sync Webhook - Local Setup"
echo "=========================================="

# Check if required tools are installed
echo "📋 Checking required tools..."

# Check for uv
if ! command -v uv &> /dev/null; then
    echo "❌ uv is required but not installed. Please install it first."
    echo "   Visit: https://github.com/astral-sh/uv"
    exit 1
fi

# Check for ngrok (optional)
if ! command -v ngrok &> /dev/null; then
    echo "⚠️  ngrok is not installed (recommended for webhook testing)"
    echo "   Install with: brew install ngrok"
    echo "   Or download from: https://ngrok.com/"
else
    echo "✅ ngrok found"
fi

# Check for gcloud (optional)
if ! command -v gcloud &> /dev/null; then
    echo "⚠️  gcloud CLI is not installed (needed for GCP deployment)"
    echo "   Install from: https://cloud.google.com/sdk/docs/install"
else
    echo "✅ gcloud CLI found"
fi

# Install dependencies
echo ""
echo "📦 Installing dependencies..."
uv sync --extra dev

# Check for .env file
if [ ! -f ".env" ]; then
    echo ""
    echo "📄 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your Google API credentials!"
    echo "   1. Go to Google Cloud Console"
    echo "   2. Create OAuth2 credentials"
    echo "   3. Update GOOGLE_DRIVE_CLIENT_ID and GOOGLE_DRIVE_CLIENT_SECRET"
fi

# Create credentials directory
echo ""
echo "📁 Setting up credentials directory..."
mkdir -p credentials

# Check for credentials
if [ ! -f "credentials/service-account-key.json" ]; then
    echo "⚠️  Service account key not found."
    echo "   Follow GCP_SETUP.md to create and download the key."
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "📖 Next steps:"
echo "1. Edit .env file with your Google API credentials"
echo "2. Follow GCP_SETUP.md for complete Google Cloud setup"
echo "3. Run 'make run' to start the development server"
echo "4. Run 'ngrok http 8080' in another terminal for webhook testing"
echo ""
echo "🔗 Quick commands:"
echo "   make run              - Start development server"
echo "   make test             - Run tests"
echo "   ngrok http 8080       - Expose local server for webhooks"
echo "   make docker-build     - Build Docker image"
echo ""
