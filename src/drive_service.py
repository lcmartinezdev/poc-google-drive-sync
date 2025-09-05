"""
Google Drive API service module
"""

import os
import json
import logging
from typing import Optional, Dict, Any
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from .config import (
    GOOGLE_DRIVE_CLIENT_ID,
    GOOGLE_DRIVE_CLIENT_SECRET,
    WEBHOOK_DOMAIN,
    WEBHOOK_ENDPOINT,
)

logger = logging.getLogger(__name__)

# Required scopes for Google Drive API
SCOPES = [
    "https://www.googleapis.com/auth/drive.readonly",
    "https://www.googleapis.com/auth/drive.metadata.readonly",
    "https://www.googleapis.com/auth/drive.file",
]


class GoogleDriveService:
    """Service class for Google Drive API operations"""

    def __init__(self):
        self.service = None
        self.credentials = None
        self._load_credentials()

    def _load_credentials(self):
        """Load stored credentials from file"""
        try:
            if os.path.exists("credentials/tokens.json"):
                with open("credentials/tokens.json", "r") as token_file:
                    creds_data = json.load(token_file)
                    self.credentials = Credentials.from_authorized_user_info(
                        creds_data, SCOPES
                    )

                # Refresh token if expired
                if (
                    self.credentials
                    and self.credentials.expired
                    and self.credentials.refresh_token
                ):
                    self.credentials.refresh(Request())
                    self._save_credentials()

                if self.credentials and self.credentials.valid:
                    self.service = build("drive", "v3", credentials=self.credentials)
                    logger.info("Google Drive service initialized successfully")
        except Exception as e:
            logger.error(f"Error loading credentials: {e}")

    def _save_credentials(self):
        """Save credentials to file"""
        try:
            if self.credentials:
                with open("credentials/tokens.json", "w") as token_file:
                    token_file.write(self.credentials.to_json())
                logger.info("Credentials saved successfully")
        except Exception as e:
            logger.error(f"Error saving credentials: {e}")

    def get_authorization_url(self) -> str:
        """Get OAuth2 authorization URL for desktop application"""
        flow = Flow.from_client_config(
            {
                "installed": {  # Changed from "web" to "installed" for desktop app
                    "client_id": GOOGLE_DRIVE_CLIENT_ID,
                    "client_secret": GOOGLE_DRIVE_CLIENT_SECRET,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "redirect_uris": ["http://localhost:8080/auth/callback"],
                }
            },
            scopes=SCOPES,
        )
        # Use proper callback endpoint for desktop applications
        flow.redirect_uri = "http://localhost:8080/auth/callback"

        authorization_url, _ = flow.authorization_url(
            access_type="offline", include_granted_scopes="true"
        )

        return authorization_url

    def handle_oauth_callback(self, authorization_code: str) -> bool:
        """Handle OAuth2 callback for desktop application and store credentials"""
        try:
            flow = Flow.from_client_config(
                {
                    "installed": {  # Changed from "web" to "installed" for desktop app
                        "client_id": GOOGLE_DRIVE_CLIENT_ID,
                        "client_secret": GOOGLE_DRIVE_CLIENT_SECRET,
                        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                        "token_uri": "https://oauth2.googleapis.com/token",
                        "redirect_uris": ["http://localhost:8080/auth/callback"],
                    }
                },
                scopes=SCOPES,
            )
            # Use proper callback endpoint for desktop applications
            flow.redirect_uri = "http://localhost:8080/auth/callback"

            # Exchange authorization code for credentials
            flow.fetch_token(code=authorization_code)
            self.credentials = flow.credentials

            # Save credentials and initialize service
            self._save_credentials()
            self.service = build("drive", "v3", credentials=self.credentials)

            logger.info("OAuth2 callback handled successfully")
            return True

        except Exception as e:
            logger.error(f"Error handling OAuth callback: {e}")
            return False

    def is_authenticated(self) -> bool:
        """Check if service is authenticated"""
        return (
            self.service is not None
            and self.credentials is not None
            and self.credentials.valid
        )

    def create_webhook_watch(
        self, folder_id: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Create a webhook watch for Drive changes"""
        if not self.is_authenticated():
            logger.error("Not authenticated with Google Drive")
            return None

        try:
            # Create watch request
            watch_request = {
                "id": f"webhook-{hash(WEBHOOK_DOMAIN)}",  # Unique channel ID
                "type": "web_hook",
                "address": f"{WEBHOOK_ENDPOINT}",
                "token": "optional-verification-token",  # Optional verification token
                "expiration": None,  # Optional expiration time
            }

            if folder_id:
                # Watch specific folder
                result = (
                    self.service.files()
                    .watch(fileId=folder_id, body=watch_request)
                    .execute()
                )
            else:
                # Watch all changes (requires domain verification)
                result = (
                    self.service.changes()
                    .watch(pageToken=self._get_start_page_token(), body=watch_request)
                    .execute()
                )

            logger.info(f"Webhook watch created: {result}")
            return result

        except HttpError as e:
            logger.error(f"HTTP error creating webhook watch: {e}")
            return None
        except Exception as e:
            logger.error(f"Error creating webhook watch: {e}")
            return None

    def create_file_watch(self, file_id: str) -> Optional[Dict[str, Any]]:
        """
        Create a webhook watch for a specific file (including content changes)

        Args:
            file_id (str): The ID of the file to watch

        Returns:
            dict: Watch information if successful, None otherwise
        """
        if not self.is_authenticated():
            logger.error("Not authenticated with Google Drive")
            return None

        try:
            # Create watch request for specific file
            watch_request = {
                "id": f"file-watch-{hash(file_id)}",  # Unique channel ID for this file
                "type": "web_hook",
                "address": f"{WEBHOOK_ENDPOINT}",
                "token": "optional-verification-token",
                "expiration": None,
            }

            # Watch specific file - this will notify on content changes too!
            result = (
                self.service.files()
                .watch(fileId=file_id, body=watch_request)
                .execute()
            )

            logger.info(f"File watch created for {file_id}: {result}")
            return result

        except HttpError as e:
            logger.error(f"HTTP error creating file watch for {file_id}: {e}")
            return None
        except Exception as e:
            logger.error(f"Error creating file watch for {file_id}: {e}")
            return None

    def _get_start_page_token(self) -> str:
        """Get the current start page token for changes"""
        try:
            response = self.service.changes().getStartPageToken().execute()
            return response.get("startPageToken")
        except Exception as e:
            logger.error(f"Error getting start page token: {e}")
            return "1"

    def stop_webhook_watch(self, channel_id: str, resource_id: str) -> bool:
        """Stop a webhook watch"""
        if not self.is_authenticated():
            logger.error("Not authenticated with Google Drive")
            return False

        try:
            stop_request = {"id": channel_id, "resourceId": resource_id}

            self.service.channels().stop(body=stop_request).execute()
            logger.info(f"Webhook watch stopped: {channel_id}")
            return True

        except Exception as e:
            logger.error(f"Error stopping webhook watch: {e}")
            return False

    def get_file_info(self, file_id: str) -> Optional[Dict[str, Any]]:
        """Get information about a specific file"""
        if not self.is_authenticated():
            logger.error("Not authenticated with Google Drive")
            return None

        try:
            file_info = (
                self.service.files()
                .get(
                    fileId=file_id,
                    fields="id,name,mimeType,modifiedTime,parents,webViewLink",
                )
                .execute()
            )

            return file_info

        except Exception as e:
            logger.error(f"Error getting file info: {e}")
            return None

    def list_recent_changes(
        self, page_token: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """List recent changes in Drive"""
        if not self.is_authenticated():
            logger.error("Not authenticated with Google Drive")
            return None

        try:
            if not page_token:
                page_token = self._get_start_page_token()

            changes = (
                self.service.changes()
                .list(
                    pageToken=page_token,
                    includeRemoved=True,
                    fields="nextPageToken,changes(fileId,file(id,name,mimeType,modifiedTime),removed)",
                )
                .execute()
            )

            return changes

        except Exception as e:
            logger.error(f"Error listing changes: {e}")
            return None

    def list_folders(self, max_results: int = 20) -> Optional[list]:
        """List folders in Google Drive"""
        if not self.is_authenticated():
            logger.error("Not authenticated with Google Drive")
            return None

        try:
            # Query for folders only (Drive API v3 syntax)
            query = "mimeType='application/vnd.google-apps.folder' and trashed=false"

            results = (
                self.service.files()
                .list(q=query, pageSize=max_results, fields="files(id,name,parents)")
                .execute()
            )

            folders = []
            for item in results.get("files", []):
                folders.append(
                    {
                        "id": item["id"],
                        "name": item["name"],
                        "parents": item.get("parents", []),
                    }
                )

            return folders

        except Exception as e:
            logger.error(f"Error listing folders: {e}")
            return None


# Global service instance
drive_service = GoogleDriveService()
