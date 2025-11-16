from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from app.models.audio import GenerateAudioRequest, GenerateAudioResponse, ErrorResponse
from app.services.elevenlabs_service import ElevenLabsService
from app.services.storage_service import get_storage_service
from app.services.database_service import database_service
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post(
    "/generate-audio",
    response_model=GenerateAudioResponse,
    responses={
        200: {"description": "Audio generated successfully"},
        400: {"model": ErrorResponse, "description": "Bad request"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    },
    summary="Generate audio from text",
    description="Convert text to speech using ElevenLabs API"
)
async def generate_audio(request: GenerateAudioRequest, background_tasks: BackgroundTasks):
    """
    Generate audio from text using ElevenLabs API
    
    Args:
        request (GenerateAudioRequest): Request body containing text, voice_id, and optional voice_settings
        background_tasks (BackgroundTasks): FastAPI background tasks
        
    Returns:
        GenerateAudioResponse: Response containing audio_id for retrieval
    """
    try:
        # Initialize services
        elevenlabs_service = ElevenLabsService()
        storage_service = get_storage_service()
        
        # Generate speech from text
        voice_settings = request.voice_settings.dict() if request.voice_settings else None
        audio_data = elevenlabs_service.generate_speech(
            text=request.text,
            voice_id=request.voice_id,
            voice_settings=voice_settings
        )
        
        # Save audio data
        audio_id = storage_service.save_audio(audio_data)
        
        # Save metadata in background task to avoid blocking the response
        def save_metadata():
            if database_service.is_connected():
                file_path = f"{audio_id}.mp3"
                database_service.save_audio_metadata(
                    audio_id=audio_id,
                    text=request.text,
                    voice_id=request.voice_id,
                    file_path=file_path
                )
        
        background_tasks.add_task(save_metadata)
        
        return GenerateAudioResponse(audio_id=audio_id)
    
    except Exception as e:
        logger.error(f"Error generating audio: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get(
    "/voices",
    responses={
        200: {"description": "List of available voices"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    },
    summary="Get available voices",
    description="Get list of available voices from ElevenLabs API"
)
async def get_voices():
    """
    Get available voices from ElevenLabs API
    
    Returns:
        Dict[str, Any]: Available voices data
    """
    try:
        elevenlabs_service = ElevenLabsService()
        voices = elevenlabs_service.get_available_voices()
        return voices
    
    except Exception as e:
        logger.error(f"Error getting voices: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))