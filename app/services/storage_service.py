import boto3
from botocore.exceptions import ClientError
from typing import Tuple, Optional
import uuid
import mimetypes
from pathlib import Path
from app.config import settings


class StorageService:
    """Service for handling file uploads to AWS S3 or Cloudinary"""
    
    def __init__(self):
        self.provider = settings.STORAGE_PROVIDER
        
        if self.provider == "s3":
            self.s3_client = boto3.client(
                's3',
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                region_name=settings.AWS_REGION
            )
            self.bucket_name = settings.AWS_BUCKET_NAME
            self.region = settings.AWS_REGION
    
    def validate_file(self, filename: str, file_size: int, allowed_types: list) -> Tuple[bool, Optional[str]]:
        """
        Validate file type and size.
        
        Args:
            filename: Name of the file
            file_size: Size of the file in bytes
            allowed_types: List of allowed MIME types
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check file size (max 10MB)
        max_size = 10 * 1024 * 1024  # 10MB in bytes
        if file_size > max_size:
            return False, f"File size exceeds maximum allowed size of 10MB"
        
        # Check file type
        mime_type, _ = mimetypes.guess_type(filename)
        if mime_type not in allowed_types:
            return False, f"File type {mime_type} is not allowed. Allowed types: {', '.join(allowed_types)}"
        
        return True, None
    
    async def upload_to_s3(
        self,
        file_content: bytes,
        filename: str,
        content_type: str,
        folder: str = "uploads"
    ) -> Tuple[str, str]:
        """
        Upload file to AWS S3.
        
        Args:
            file_content: Binary content of the file
            filename: Original filename
            content_type: MIME type of the file
            folder: S3 folder/prefix
        
        Returns:
            Tuple of (full_url, thumbnail_url)
        """
        try:
            # Generate unique filename
            file_extension = Path(filename).suffix
            unique_filename = f"{folder}/{uuid.uuid4()}{file_extension}"
            
            # Upload to S3
            # Note: ACL removed - bucket should have public access configured via bucket policy
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=unique_filename,
                Body=file_content,
                ContentType=content_type
            )
            
            # Generate URL
            url = f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/{unique_filename}"
            
            # For now, use the same URL for thumbnail
            # In production, you'd generate an actual thumbnail
            thumbnail_url = url
            
            return url, thumbnail_url
            
        except ClientError as e:
            raise Exception(f"Failed to upload to S3: {str(e)}")
    
    async def upload_file(
        self,
        file_content: bytes,
        filename: str,
        content_type: str,
        folder: str = "uploads"
    ) -> dict:
        """
        Upload file to configured storage provider.
        
        Args:
            file_content: Binary content of the file
            filename: Original filename
            content_type: MIME type of the file
            folder: Storage folder/prefix
        
        Returns:
            Dictionary with url, thumbnail_url, file_size, and dimensions
        """
        if self.provider == "s3":
            url, thumbnail_url = await self.upload_to_s3(
                file_content, filename, content_type, folder
            )
        else:
            # Cloudinary implementation would go here
            raise NotImplementedError("Cloudinary support not yet implemented")
        
        # Get file size
        file_size = len(file_content)
        
        # For images, you could extract dimensions here
        # For now, returning placeholder dimensions
        dimensions = {
            "width": 0,
            "height": 0
        }
        
        return {
            "url": url,
            "thumbnail_url": thumbnail_url,
            "file_size": file_size,
            "dimensions": dimensions
        }


# Singleton instance
storage_service = StorageService()
