from pydantic import BaseModel, Field, validator
from typing import Dict, Any, Optional, List
import uuid

class VoiceSettings(BaseModel):
    stability: float = Field(0.5, ge=0.0, le=1.0, description="Voice stability (0.0 to 1.0)")
    similarity_boost: float = Field(0.5, ge=0.0, le=1.0, description="Similarity boost (0.0 to 1.0)")

class GenerateAudioRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000, description="Text content to convert to speech")
    voice_id: str = Field(..., description="ElevenLabs voice ID")
    voice_settings: Optional[VoiceSettings] = Field(None, description="Voice settings")
    
    @validator('text')
    def text_not_empty(cls, v):
        if not v.strip():
            raise ValueError('Text cannot be empty')
        return v

class GenerateAudioResponse(BaseModel):
    audio_id: str = Field(..., description="Unique audio ID for retrieval")
    message: str = Field("Audio generated successfully", description="Status message")

class AudioMetadata(BaseModel):
    audio_id: str
    text: str
    voice_id: str
    created_at: str
    status: str
    user_id: Optional[str] = None

class AudioHistoryResponse(BaseModel):
    items: List[AudioMetadata]
    total: int
    page: int
    page_size: int

class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None