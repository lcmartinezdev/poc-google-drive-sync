"""
Processing modules for Google Drive webhook events
"""

import logging
import uuid
from datetime import datetime

from .drive_service import drive_service

logger = logging.getLogger(__name__)


def process_drive_change(webhook_data):
    """
    Process Google Drive file change notifications

    Args:
        webhook_data (dict): The webhook payload from Google Drive

    Returns:
        dict: Processing result
    """
    # Extract relevant information from webhook headers
    channel_id = webhook_data.get("channel_id")
    resource_id = webhook_data.get("resource_id")
    resource_state = webhook_data.get("resource_state")
    resource_uri = webhook_data.get("resource_uri")
    message_number = webhook_data.get("message_number")

    logger.info(
        f"Processing Drive change: state={resource_state}, resource_id={resource_id}, message={message_number}"
    )

    # Handle different resource states
    if resource_state == "sync":
        logger.info("Received initial sync notification - no action needed")
        return {
            "change_type": "sync",
            "resource_id": resource_id,
            "channel_id": channel_id,
            "message_number": message_number,
            "processed_at": datetime.now().isoformat(),
            "status": "acknowledged",
        }

    # For actual file changes, we need to extract file ID from resource_uri
    file_id = None
    if resource_uri:
        # Extract file ID from URI like: https://www.googleapis.com/drive/v3/files/FILE_ID?alt=json
        try:
            file_id = resource_uri.split("/files/")[1].split("?")[0]
        except (IndexError, AttributeError):
            logger.warning(
                f"Could not extract file ID from resource_uri: {resource_uri}"
            )

    if not file_id:
        logger.warning("No file ID found in webhook - cannot process file change")
        return {
            "change_type": "unknown",
            "resource_id": resource_id,
            "processed_at": datetime.now().isoformat(),
            "status": "failed",
            "error": "No file ID found",
        }

    # Authenticate and fetch file details
    if not drive_service.is_authenticated():
        logger.error("Google Drive service not authenticated")
        return {
            "change_type": "file_change",
            "file_id": file_id,
            "processed_at": datetime.now().isoformat(),
            "status": "failed",
            "error": "Not authenticated with Google Drive",
        }

    # Fetch actual file information from Google Drive API
    try:
        file_info = drive_service.get_file_info(file_id)

        if not file_info:
            logger.warning(f"File {file_id} not found or not accessible")
            return {
                "change_type": "file_deleted",
                "file_id": file_id,
                "processed_at": datetime.now().isoformat(),
                "status": "completed",
            }

        # Determine change type based on file state
        change_type = "file_modified"
        if resource_state == "exists":
            change_type = "file_created"
        elif resource_state == "not_exists":
            change_type = "file_deleted"

        # Generate the file URL based on mime type
        file_url = None
        mime_type = file_info.get("mimeType")

        if mime_type:
            if "google-apps" in mime_type:
                # Google Workspace files (Docs, Sheets, Slides, etc.)
                file_url = f"https://drive.google.com/open?id={file_id}"
            else:
                # Regular files
                file_url = f"https://drive.google.com/file/d/{file_id}/view"

        logger.info(
            f"Successfully processed file change: {file_info.get('name')} ({file_id})"
        )

        # TODO: Implement actual sync logic here:
        # 1. Download file if it's a new/modified file
        # 2. Update local storage
        # 3. Handle file permissions
        # 4. Send notifications if needed

        return {
            "change_type": change_type,
            "file_id": file_id,
            "file_name": file_info.get("name"),
            "file_url": file_url,
            "file_size": file_info.get("size"),
            "mime_type": file_info.get("mimeType"),
            "modified_time": file_info.get("modifiedTime"),
            "owners": [
                owner.get("emailAddress") for owner in file_info.get("owners", [])
            ],
            "resource_id": resource_id,
            "channel_id": channel_id,
            "message_number": message_number,
            "processed_at": datetime.now().isoformat(),
            "status": "completed",
        }

    except Exception as e:
        logger.error(f"Error processing file change for {file_id}: {e}")
        return {
            "change_type": "file_change",
            "file_id": file_id,
            "processed_at": datetime.now().isoformat(),
            "status": "failed",
            "error": str(e),
        }


def process_folder_change(webhook_data):
    """
    Process Google Drive folder change notifications

    Args:
        webhook_data (dict): The webhook payload from Google Drive

    Returns:
        dict: Processing result
    """
    # Extract relevant information from webhook headers
    channel_id = webhook_data.get("channel_id")
    resource_id = webhook_data.get("resource_id")
    resource_state = webhook_data.get("resource_state")
    resource_uri = webhook_data.get("resource_uri")
    message_number = webhook_data.get("message_number")

    logger.info(
        f"Processing folder change: state={resource_state}, resource_id={resource_id}"
    )

    # Handle sync notifications
    if resource_state == "sync":
        logger.info("Received folder sync notification - no action needed")
        return {
            "change_type": "folder_sync",
            "resource_id": resource_id,
            "processed_at": datetime.now().isoformat(),
            "status": "acknowledged",
        }

    # Extract folder ID from resource URI
    folder_id = None
    if resource_uri:
        try:
            folder_id = resource_uri.split("/files/")[1].split("?")[0]
        except (IndexError, AttributeError):
            logger.warning(
                f"Could not extract folder ID from resource_uri: {resource_uri}"
            )

    if not folder_id:
        return {
            "change_type": "unknown",
            "resource_id": resource_id,
            "processed_at": datetime.now().isoformat(),
            "status": "failed",
            "error": "No folder ID found",
        }

    # Authenticate and process folder changes
    if not drive_service.is_authenticated():
        logger.error("Google Drive service not authenticated")
        return {
            "change_type": "folder_change",
            "folder_id": folder_id,
            "processed_at": datetime.now().isoformat(),
            "status": "failed",
            "error": "Not authenticated with Google Drive",
        }

    try:
        # Get folder information
        folder_info = drive_service.get_file_info(folder_id)

        if not folder_info:
            logger.warning(f"Folder {folder_id} not found or not accessible")
            return {
                "change_type": "folder_deleted",
                "folder_id": folder_id,
                "processed_at": datetime.now().isoformat(),
                "status": "completed",
            }

        # Get recent changes in the folder
        changes_data = drive_service.list_recent_changes(page_token=None)
        recent_changes = []

        if changes_data and "changes" in changes_data:
            for change in changes_data["changes"][:10]:  # Get last 10 changes
                if change.get("file") and folder_id in change.get("file", {}).get(
                    "parents", []
                ):
                    file_id = change["fileId"]
                    file_data = change.get("file", {})
                    mime_type = file_data.get("mimeType")

                    # Generate file URL
                    file_url = None
                    if mime_type:
                        if "google-apps" in mime_type:
                            file_url = f"https://drive.google.com/open?id={file_id}"
                        else:
                            file_url = f"https://drive.google.com/file/d/{file_id}/view"

                    recent_changes.append(
                        {
                            "file_id": file_id,
                            "file_name": file_data.get("name"),
                            "file_url": file_url,
                            "mime_type": mime_type,
                            "change_type": "removed"
                            if change.get("removed")
                            else "modified",
                        }
                    )

        # Generate folder URL
        folder_url = f"https://drive.google.com/drive/folders/{folder_id}"

        logger.info(
            f"Successfully processed folder change: {folder_info.get('name')} ({folder_id})"
        )
        logger.info(f"Found {len(recent_changes)} recent changes in folder")

        # TODO: Implement actual folder sync logic here:
        # 1. Scan folder contents for changes
        # 2. Download new/modified files
        # 3. Remove deleted files from local storage
        # 4. Update folder structure
        # 5. Handle permission changes

        return {
            "change_type": "folder_modified",
            "folder_id": folder_id,
            "folder_name": folder_info.get("name"),
            "folder_url": folder_url,
            "recent_changes": recent_changes,
            "resource_id": resource_id,
            "channel_id": channel_id,
            "message_number": message_number,
            "processed_at": datetime.now().isoformat(),
            "status": "completed",
        }

    except Exception as e:
        logger.error(f"Error processing folder change for {folder_id}: {e}")
        return {
            "change_type": "folder_change",
            "folder_id": folder_id,
            "processed_at": datetime.now().isoformat(),
            "status": "failed",
            "error": str(e),
        }


def trigger_sync(sync_type="full"):
    """
    Trigger a synchronization operation

    Args:
        sync_type (str): Type of sync - 'full', 'incremental', or 'specific'

    Returns:
        dict: Sync operation details
    """
    sync_id = str(uuid.uuid4())
    start_time = datetime.now()

    logger.info(f"Starting {sync_type} sync with ID: {sync_id}")

    if not drive_service.is_authenticated():
        logger.error("Google Drive service not authenticated")
        return {
            "sync_id": sync_id,
            "sync_type": sync_type,
            "started_at": start_time.isoformat(),
            "status": "failed",
            "error": "Not authenticated with Google Drive",
        }

    try:
        sync_results = {
            "files_processed": 0,
            "files_updated": 0,
            "files_downloaded": 0,
            "errors": [],
        }

        if sync_type == "full":
            # Full sync: Get all folders and their contents
            folders = drive_service.list_folders(max_results=100)
            if folders:
                logger.info(f"Found {len(folders)} folders for full sync")
                sync_results["folders_found"] = len(folders)

                # TODO: Process each folder and its files
                # for folder in folders:
                #     process_folder_contents(folder['id'])

        elif sync_type == "incremental":
            # Incremental sync: Get recent changes
            changes_data = drive_service.list_recent_changes(page_token=None)
            if changes_data and "changes" in changes_data:
                changes = changes_data["changes"]
                logger.info(f"Found {len(changes)} changes for incremental sync")
                sync_results["changes_found"] = len(changes)

                # TODO: Process each change
                # for change in changes:
                #     process_file_change(change)

        # Calculate duration
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()

        logger.info(f"Sync {sync_id} completed in {duration:.2f} seconds")

        return {
            "sync_id": sync_id,
            "sync_type": sync_type,
            "started_at": start_time.isoformat(),
            "completed_at": end_time.isoformat(),
            "duration_seconds": duration,
            "status": "completed",
            "results": sync_results,
        }

    except Exception as e:
        logger.error(f"Error during {sync_type} sync {sync_id}: {e}")
        return {
            "sync_id": sync_id,
            "sync_type": sync_type,
            "started_at": start_time.isoformat(),
            "status": "failed",
            "error": str(e),
        }
