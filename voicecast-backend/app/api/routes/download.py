from fastapi import APIRouter, HTTPException, Response
from fastapi.responses import StreamingResponse
from app.services.storage_service import get_storage_service
from app.services.database_service import database_service
from app.models.audio import ErrorResponse
import logging
from typing import Optional
import os

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get(
    "/download/{audio_id}",
    responses={
        200: {"description": "Audio file stream", "content": {"audio/mpeg": {}}},
        404: {"model": ErrorResponse, "description": "Audio file not found"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    },
    summary="Download audio file",
    description="Stream or download the generated MP3 audio file"
)
async def download_audio(audio_id: str, download: bool = False):
    """
    Stream or download the generated MP3 audio file
    
    Args:
        audio_id (str): Unique audio ID
        download (bool): Whether to force download (Content-Disposition: attachment)
        
    Returns:
        StreamingResponse: Audio file stream
    """
    try:
        storage_service = get_storage_service()
        file_path, content_type = storage_service.get_audio_file(audio_id)
        
        if not file_path or not content_type:
            logger.warning(f"Audio file not found: {audio_id}")
            raise HTTPException(status_code=404, detail="Audio file not found")
        
        # Get metadata if available
        metadata = None
        if database_service.is_connected():
            metadata = database_service.get_audio_metadata(audio_id)
        
        # Determine filename
        filename = f"voicecast_{audio_id}.mp3"
        if metadata and metadata.get("text"):
            # Create a filename based on the first few words of the text
            text_words = metadata["text"].split()[:5]
            text_filename = "_".join(text_words).lower()
            # Remove special characters
            text_filename = "".join(c for c in text_filename if c.isalnum() or c == "_")
            if text_filename:
                filename = f"{text_filename}_{audio_id}.mp3"
        
        # Handle different storage types
        if hasattr(file_path, "read"):  # S3 file-like object
            def iterfile():
                yield from file_path
            
            headers = {
                "Content-Disposition": f"{'attachment' if download else 'inline'}; filename=\"{filename}\""
            }
            
            return StreamingResponse(
                iterfile(),
                media_type=content_type,
                headers=headers
            )
        else:  # Local file path
            def iterfile():
                with open(file_path, "rb") as f:
                    yield from f
            
            headers = {
                "Content-Disposition": f"{'attachment' if download else 'inline'}; filename=\"{filename}\""
            }
            
            return StreamingResponse(
                iterfile(),
                media_type=content_type,
                headers=headers
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading audio: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete(
    "/audio/{audio_id}",
    responses={
        200: {"description": "Audio file deleted successfully"},
        404: {"model": ErrorResponse, "description": "Audio file not found"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    },
    summary="Delete audio file",
    description="Delete the generated audio file and its metadata"
)
async def delete_audio(audio_id: str):
    """
    Delete the generated audio file and its metadata
    
    Args:
        audio_id (str): Unique audio ID
        
    Returns:
        dict: Success message
    """
    try:
        storage_service = get_storage_service()
        
        # Delete the audio file
        file_deleted = storage_service.delete_audio(audio_id)
        
        if not file_deleted:
            raise HTTPException(status_code=404, detail="Audio file not found")
        
        # Delete metadata if available
        if database_service.is_connected():
            database_service.delete_audio_metadata(audio_id)
        
        return {"message": "Audio file deleted successfully"}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting audio: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))