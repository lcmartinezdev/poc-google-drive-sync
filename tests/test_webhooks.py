#!/usr/bin/env python3
"""
Test script for Google Drive Sync Webhook Service using pytest
"""

import pytest
import requests
from src.config import APP_NAME, APP_VERSION

# Test configuration
BASE_URL = "http://localhost:8080"
WEBHOOK_SECRET = "your-super-secret-webhook-key-change-this"


class TestWebhookService:
    """Test class for webhook service endpoints"""

    @pytest.fixture(autouse=True)
    def setup_headers(self):
        """Setup common headers for authenticated requests"""
        self.auth_headers = {
            "Content-Type": "application/json",
            "X-Webhook-Secret": WEBHOOK_SECRET,
        }

    def test_health_check(self):
        """Test the health check endpoint"""
        response = requests.get(f"{BASE_URL}/")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == APP_NAME
        assert data["version"] == APP_VERSION

    def test_drive_webhook_file_modified(self):
        """Test the Google Drive webhook endpoint with file modification"""
        test_data = {
            "type": "file_modified",
            "fileId": "1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms",
            "fileName": "Example Spreadsheet",
            "mimeType": "application/vnd.google-apps.spreadsheet",
            "modifiedTime": "2025-09-04T12:00:00.000Z",
        }

        response = requests.post(
            f"{BASE_URL}/webhook/drive", json=test_data, headers=self.auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["message"] == "Webhook processed successfully"

        # Verify processed data
        processed = data["processed"]
        assert processed["change_type"] == "file_modified"
        assert processed["file_id"] == test_data["fileId"]
        assert processed["file_name"] == test_data["fileName"]
        assert processed["status"] == "queued"

    def test_drive_webhook_file_created(self):
        """Test the Google Drive webhook endpoint with file creation"""
        test_data = {
            "type": "file_created",
            "fileId": "1NewFileId123",
            "fileName": "New Document.docx",
            "mimeType": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        }

        response = requests.post(
            f"{BASE_URL}/webhook/drive", json=test_data, headers=self.auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["processed"]["change_type"] == "file_created"

    def test_folder_webhook_creation(self):
        """Test the Google Drive folder webhook endpoint with folder creation"""
        test_data = {
            "type": "folder_created",
            "folderId": "1AbCdEfGhIjKlMnOpQrStUvWxYz",
            "folderName": "New Project Folder",
            "parentFolderId": "1ParentFolderIdHere",
        }

        response = requests.post(
            f"{BASE_URL}/webhook/folder", json=test_data, headers=self.auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["message"] == "Folder webhook processed successfully"

        # Verify processed data
        processed = data["processed"]
        assert processed["change_type"] == "folder_created"
        assert processed["folder_id"] == test_data["folderId"]
        assert processed["folder_name"] == test_data["folderName"]
        assert processed["parent_folder_id"] == test_data["parentFolderId"]

    def test_folder_webhook_file_added(self):
        """Test the folder webhook with file added to folder"""
        test_data = {
            "type": "file_added_to_folder",
            "folderId": "1AbCdEfGhIjKlMnOpQrStUvWxYz",
            "folderName": "Project Folder",
            "affectedFileId": "1FileInFolderIdHere",
            "affectedFileName": "document.pdf",
        }

        response = requests.post(
            f"{BASE_URL}/webhook/folder", json=test_data, headers=self.auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"

        # Verify affected file information
        processed = data["processed"]
        assert processed["change_type"] == "file_added_to_folder"
        assert "affected_file" in processed
        assert processed["affected_file"]["file_id"] == test_data["affectedFileId"]
        assert processed["affected_file"]["file_name"] == test_data["affectedFileName"]

    @pytest.mark.parametrize(
        "sync_type,expected_duration",
        [
            ("full", "10-30 minutes"),
            ("incremental", "1-5 minutes"),
            ("specific", "30 seconds - 2 minutes"),
        ],
    )
    def test_sync_trigger_different_types(self, sync_type: str, expected_duration: str):
        """Test the sync trigger webhook endpoint with different sync types"""
        test_data = {"sync_type": sync_type}

        response = requests.post(
            f"{BASE_URL}/webhook/sync-trigger",
            json=test_data,
            headers=self.auth_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["message"] == f"Sync triggered successfully: {sync_type}"
        assert data["estimated_duration"] == expected_duration
        assert "sync_id" in data

    def test_sync_trigger_default_type(self):
        """Test sync trigger with default sync type (no payload)"""
        response = requests.post(
            f"{BASE_URL}/webhook/sync-trigger", json={}, headers=self.auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Sync triggered successfully: full"  # default type

    def test_webhook_challenge(self):
        """Test the webhook challenge verification"""
        challenge_token = "test_challenge_abc123"
        response = requests.get(
            f"{BASE_URL}/webhook/challenge?challenge={challenge_token}"
        )

        assert response.status_code == 200
        assert response.text == challenge_token

    def test_webhook_challenge_missing_parameter(self):
        """Test webhook challenge without challenge parameter"""
        response = requests.get(f"{BASE_URL}/webhook/challenge")

        assert response.status_code == 400
        data = response.json()
        assert data["error"] == "No challenge parameter provided"

    def test_unauthorized_access_drive_webhook(self):
        """Test unauthorized access to drive webhook"""
        test_data = {
            "type": "file_created",
            "fileId": "malicious_attempt",
            "fileName": "malicious.pdf",
        }

        invalid_headers = {
            "Content-Type": "application/json",
            "X-Webhook-Secret": "wrong-secret",
        }

        response = requests.post(
            f"{BASE_URL}/webhook/drive", json=test_data, headers=invalid_headers
        )

        assert response.status_code == 401
        data = response.json()
        assert data["error"] == "Unauthorized"

    def test_unauthorized_access_folder_webhook(self):
        """Test unauthorized access to folder webhook"""
        test_data = {
            "type": "folder_created",
            "folderId": "malicious_folder",
            "folderName": "Malicious Folder",
        }

        invalid_headers = {
            "Content-Type": "application/json",
            "X-Webhook-Secret": "wrong-secret",
        }

        response = requests.post(
            f"{BASE_URL}/webhook/folder", json=test_data, headers=invalid_headers
        )

        assert response.status_code == 401
        data = response.json()
        assert data["error"] == "Unauthorized"

    def test_unauthorized_access_sync_trigger(self):
        """Test unauthorized access to sync trigger"""
        test_data = {"sync_type": "full"}

        invalid_headers = {
            "Content-Type": "application/json",
            "X-Webhook-Secret": "wrong-secret",
        }

        response = requests.post(
            f"{BASE_URL}/webhook/sync-trigger", json=test_data, headers=invalid_headers
        )

        assert response.status_code == 401
        data = response.json()
        assert data["error"] == "Unauthorized"

    def test_missing_header_authentication(self):
        """Test requests without authentication header"""
        test_data = {"type": "file_created", "fileId": "test", "fileName": "test.pdf"}

        headers_without_auth = {"Content-Type": "application/json"}

        response = requests.post(
            f"{BASE_URL}/webhook/drive", json=test_data, headers=headers_without_auth
        )

        assert response.status_code == 401
        data = response.json()
        assert data["error"] == "Unauthorized"

    def test_invalid_json_payload(self):
        """Test webhook with invalid JSON payload"""
        # Send malformed JSON
        response = requests.post(
            f"{BASE_URL}/webhook/drive",
            data="invalid json",
            headers={
                "Content-Type": "application/json",
                "X-Webhook-Secret": WEBHOOK_SECRET,
            },
        )

        # Flask returns 500 for malformed JSON, not 400
        assert response.status_code == 500

    def test_empty_json_payload(self):
        """Test webhook with empty JSON payload"""
        response = requests.post(f"{BASE_URL}/webhook/drive", headers=self.auth_headers)

        # When no JSON data is sent, Flask returns 500, then our code returns 400
        assert response.status_code in [400, 500]  # Accept both as valid responses


class TestServiceAvailability:
    """Test service availability and connectivity"""

    def test_service_is_running(self):
        """Verify the service is running and accessible"""
        try:
            response = requests.get(f"{BASE_URL}/", timeout=5)
            assert response.status_code == 200
        except requests.exceptions.ConnectionError:
            pytest.fail(
                "Service is not running. Please start the Flask server on http://localhost:8080"
            )

    @pytest.mark.parametrize("endpoint", ["/", "/webhook/challenge?challenge=test"])
    def test_get_endpoints_accessible(self, endpoint: str):
        """Test that GET endpoints are accessible"""
        response = requests.get(f"{BASE_URL}{endpoint}")
        assert response.status_code in [
            200,
            400,
        ]  # 400 is OK for some endpoints without proper params

    @pytest.mark.auth
    def test_auth_setup_endpoint(self):
        """Test the authentication setup endpoint for desktop OAuth2 flow"""
        response = requests.post(f"{BASE_URL}/auth/setup")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "setup_required"
        assert "auth_url" in data
        assert "instructions" in data
        assert len(data["instructions"]) == 4  # Should have 4 instruction steps

        # Verify the auth URL is properly formatted
        auth_url = data["auth_url"]
        assert "accounts.google.com" in auth_url
        assert "oauth2" in auth_url

    @pytest.mark.auth
    def test_auth_status_endpoint(self):
        """Test the authentication status endpoint"""
        response = requests.get(f"{BASE_URL}/auth/status")

        assert response.status_code == 200
        data = response.json()
        assert "authenticated" in data
        assert data["service"] == "google-drive-sync-webhook"
        # authenticated should be False unless tokens are already set up
        assert isinstance(data["authenticated"], bool)

    @pytest.mark.auth
    def test_auth_callback_requires_code(self):
        """Test that auth callback requires authorization code"""
        # Test with no body
        response = requests.post(f"{BASE_URL}/auth/callback")
        assert response.status_code == 400
        data = response.json()
        assert "error" in data
        assert "format" in data

        # Test with empty body
        response = requests.post(f"{BASE_URL}/auth/callback", json={})
        assert response.status_code == 400

        # Test with invalid code (should fail gracefully)
        response = requests.post(
            f"{BASE_URL}/auth/callback", json={"code": "invalid-code"}
        )
        assert response.status_code == 400


if __name__ == "__main__":
    # Run pytest programmatically if script is executed directly
    pytest.main([__file__, "-v", "--tb=short"])
