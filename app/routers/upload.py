from fastapi import APIRouter, UploadFile, File, HTTPException, status
from typing import Dict
from app.services.storage_service import storage_service

router = APIRouter()

# Allowed image MIME types
ALLOWED_IMAGE_TYPES = [
    "image/jpeg",
    "image/jpg",
    "image/png",
    "image/webp"
]


@router.post("/background", response_model=Dict)
async def upload_background_image(
    file: UploadFile = File(...)
):
    """
    Upload a background image for a wedding card.
    
    Requirements: 6.1, 6.2, 6.3, 6.4, 6.5, 6.6, 12.2
    
    Validates:
    - File type (JPEG, PNG, WebP)
    - File size (max 10MB)
    
    Returns:
    - url: Public URL of the uploaded image
    - thumbnail_url: URL of the thumbnail (same as url for now)
    - file_size: Size of the file in bytes
    - dimensions: Width and height of the image
    """
    try:
        # Read file content
        file_content = await file.read()
        file_size = len(file_content)
        
        # Validate file
        is_valid, error_message = storage_service.validate_file(
            file.filename,
            file_size,
            ALLOWED_IMAGE_TYPES
        )
        
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_message
            )
        
        # Upload file
        result = await storage_service.upload_file(
            file_content=file_content,
            filename=file.filename,
            content_type=file.content_type,
            folder="backgrounds"
        )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload background image: {str(e)}"
        )


@router.post("/couple-image", response_model=Dict)
async def upload_couple_image(
    file: UploadFile = File(...)
):
    """
    Upload a couple image for a wedding card.
    
    Requirements: 6.1, 6.2, 6.3, 6.4, 6.5, 6.6, 12.2
    
    Validates:
    - File type (JPEG, PNG, WebP)
    - File size (max 10MB)
    
    Returns:
    - url: Public URL of the uploaded image
    - thumbnail_url: URL of the thumbnail (same as url for now)
    - file_size: Size of the file in bytes
    - dimensions: Width and height of the image
    """
    try:
        # Read file content
        file_content = await file.read()
        file_size = len(file_content)
        
        # Validate file
        is_valid, error_message = storage_service.validate_file(
            file.filename,
            file_size,
            ALLOWED_IMAGE_TYPES
        )
        
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_message
            )
        
        # Upload file
        result = await storage_service.upload_file(
            file_content=file_content,
            filename=file.filename,
            content_type=file.content_type,
            folder="couple-images"
        )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload couple image: {str(e)}"
        )
