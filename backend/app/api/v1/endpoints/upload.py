from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import Optional
import shutil
import os
import tempfile
import logging

from app.models import UploadResponse
from app.services.ingestion_service import ingestion_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/", response_model=UploadResponse)
async def upload_csv(
    file: UploadFile = File(...),
    uploaded_by: str = Form(...),
    uploaded_by_email: str = Form(...),
):
    """
    Upload LinkedIn CSV file for processing.

    - **file**: CSV file upload
    - **uploaded_by**: Name of person uploading
    - **uploaded_by_email**: Email of person uploading
    """
    # Validate file extension
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="File must be a CSV")

    # Save uploaded file temporarily
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as temp_file:
            shutil.copyfileobj(file.file, temp_file)
            temp_path = temp_file.name

        logger.info(f"Processing upload: {file.filename} from {uploaded_by_email}")

        # Process the upload
        result = ingestion_service.process_upload(
            file_path=temp_path,
            filename=file.filename,
            uploaded_by=uploaded_by,
            uploaded_by_email=uploaded_by_email,
        )

        # Clean up temp file
        os.remove(temp_path)

        return result

    except Exception as e:
        logger.error(f"Upload failed: {e}")
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status/{upload_id}")
async def get_upload_status(upload_id: str):
    """Get status of a specific upload."""
    from app.db.postgres_client import postgres_client

    upload = postgres_client.get_upload(upload_id)

    if not upload:
        raise HTTPException(status_code=404, detail="Upload not found")

    return {
        "upload_id": upload.id,
        "filename": upload.filename,
        "uploaded_by": upload.uploaded_by,
        "status": upload.status,
        "row_count": upload.row_count,
        "created_at": upload.created_at.isoformat(),
        "completed_at": upload.completed_at.isoformat() if upload.completed_at else None,
        "error_message": upload.error_message,
    }
