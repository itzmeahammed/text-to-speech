import os
import uuid
from pathlib import Path
from typing import Optional, BinaryIO, Tuple
import logging
from app.config import settings

logger = logging.getLogger(__name__)

class LocalStorageService:
    def __init__(self):
        self.storage_path = Path(settings.LOCAL_STORAGE_PATH)
        self.storage_path.mkdir(parents=True, exist_ok=True)
    
    def save_audio(self, audio_data: bytes, file_extension: str = "mp3") -> str:
        """
        Save audio data to local storage
        
        Args:
            audio_data (bytes): Audio data to save
            file_extension (str): File extension (default: mp3)
            
        Returns:
            str: Unique audio ID
        """
        audio_id = str(uuid.uuid4())
        file_path = self.storage_path / f"{audio_id}.{file_extension}"
        
        try:
            with open(file_path, "wb") as f:
                f.write(audio_data)
            
            logger.info(f"Saved audio file to {file_path}")
            return audio_id
        except Exception as e:
            logger.error(f"Error saving audio file: {str(e)}")
            raise
    
    def get_audio_file(self, audio_id: str, file_extension: str = "mp3") -> Tuple[Optional[Path], Optional[str]]:
        """
        Get audio file path by ID
        
        Args:
            audio_id (str): Audio ID
            file_extension (str): File extension (default: mp3)
            
        Returns:
            Tuple[Optional[Path], Optional[str]]: Tuple of (file_path, content_type)
        """
        file_path = self.storage_path / f"{audio_id}.{file_extension}"
        
        if not file_path.exists():
            logger.warning(f"Audio file not found: {file_path}")
            return None, None
        
        content_type = "audio/mpeg" if file_extension.lower() == "mp3" else "application/octet-stream"
        return file_path, content_type
    
    def delete_audio(self, audio_id: str, file_extension: str = "mp3") -> bool:
        """
        Delete audio file by ID
        
        Args:
            audio_id (str): Audio ID
            file_extension (str): File extension (default: mp3)
            
        Returns:
            bool: True if deleted successfully, False otherwise
        """
        file_path = self.storage_path / f"{audio_id}.{file_extension}"
        
        if not file_path.exists():
            logger.warning(f"Audio file not found for deletion: {file_path}")
            return False
        
        try:
            os.remove(file_path)
            logger.info(f"Deleted audio file: {file_path}")
            return True
        except Exception as e:
            logger.error(f"Error deleting audio file: {str(e)}")
            return False


class S3StorageService:
    def __init__(self):
        import boto3
        self.s3_client = boto3.client(
            's3',
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_S3_REGION
        )
        self.bucket_name = settings.AWS_S3_BUCKET
    
    def save_audio(self, audio_data: bytes, file_extension: str = "mp3") -> str:
        """
        Save audio data to S3 storage
        
        Args:
            audio_data (bytes): Audio data to save
            file_extension (str): File extension (default: mp3)
            
        Returns:
            str: Unique audio ID
        """
        audio_id = str(uuid.uuid4())
        object_key = f"audio/{audio_id}.{file_extension}"
        
        try:
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=object_key,
                Body=audio_data,
                ContentType="audio/mpeg" if file_extension.lower() == "mp3" else "application/octet-stream"
            )
            
            logger.info(f"Saved audio file to S3: {object_key}")
            return audio_id
        except Exception as e:
            logger.error(f"Error saving audio file to S3: {str(e)}")
            raise
    
    def get_audio_file(self, audio_id: str, file_extension: str = "mp3") -> Tuple[Optional[BinaryIO], Optional[str]]:
        """
        Get audio file from S3 by ID
        
        Args:
            audio_id (str): Audio ID
            file_extension (str): File extension (default: mp3)
            
        Returns:
            Tuple[Optional[BinaryIO], Optional[str]]: Tuple of (file_stream, content_type)
        """
        object_key = f"audio/{audio_id}.{file_extension}"
        content_type = "audio/mpeg" if file_extension.lower() == "mp3" else "application/octet-stream"
        
        try:
            response = self.s3_client.get_object(Bucket=self.bucket_name, Key=object_key)
            return response['Body'], content_type
        except Exception as e:
            logger.error(f"Error retrieving audio file from S3: {str(e)}")
            return None, None
    
    def delete_audio(self, audio_id: str, file_extension: str = "mp3") -> bool:
        """
        Delete audio file from S3 by ID
        
        Args:
            audio_id (str): Audio ID
            file_extension (str): File extension (default: mp3)
            
        Returns:
            bool: True if deleted successfully, False otherwise
        """
        object_key = f"audio/{audio_id}.{file_extension}"
        
        try:
            self.s3_client.delete_object(Bucket=self.bucket_name, Key=object_key)
            logger.info(f"Deleted audio file from S3: {object_key}")
            return True
        except Exception as e:
            logger.error(f"Error deleting audio file from S3: {str(e)}")
            return False


def get_storage_service():
    """
    Factory function to get the appropriate storage service based on configuration
    
    Returns:
        Union[LocalStorageService, S3StorageService]: Storage service instance
    """
    if settings.STORAGE_TYPE.lower() == "s3":
        if not all([settings.AWS_ACCESS_KEY_ID, settings.AWS_SECRET_ACCESS_KEY, settings.AWS_S3_BUCKET]):
            logger.warning("S3 storage selected but credentials are missing. Falling back to local storage.")
            return LocalStorageService()
        return S3StorageService()
    else:
        return LocalStorageService()