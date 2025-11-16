import requests
from app.config import settings
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class ElevenLabsService:
    def __init__(self):
        self.api_key = settings.ELEVENLABS_API_KEY
        self.base_url = settings.ELEVENLABS_BASE_URL
        self.headers = {
            "xi-api-key": self.api_key,
            "Content-Type": "application/json"
        }
    
    def generate_speech(self, text: str, voice_id: str, voice_settings: Optional[Dict[str, Any]] = None) -> bytes:
        """
        Generate speech from text using ElevenLabs API
        
        Args:
            text (str): Text to convert to speech
            voice_id (str): Voice ID to use for generation
            voice_settings (Dict[str, Any], optional): Voice settings
            
        Returns:
            bytes: Audio data as bytes
        """
        if voice_settings is None:
            voice_settings = {
                "stability": 0.5,
                "similarity_boost": 0.5
            }
        
        url = f"{self.base_url}/text-to-speech/{voice_id}"
        
        payload = {
            "text": text,
            "voice_settings": voice_settings
        }
        
        logger.info(f"Sending request to ElevenLabs API for voice_id: {voice_id}")
        
        try:
            response = requests.post(url, json=payload, headers=self.headers)
            response.raise_for_status()
            
            logger.info("Successfully generated speech from ElevenLabs API")
            return response.content
        except requests.exceptions.RequestException as e:
            error_msg = f"ElevenLabs API error: {str(e)}"
            if hasattr(e, 'response') and e.response is not None:
                error_msg += f" - Status code: {e.response.status_code}, Response: {e.response.text}"
            
            logger.error(error_msg)
            raise Exception(error_msg)
    
    def get_available_voices(self) -> Dict[str, Any]:
        """
        Get available voices from ElevenLabs API
        
        Returns:
            Dict[str, Any]: Available voices data
        """
        url = f"{self.base_url}/voices"
        
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            
            return response.json()
        except requests.exceptions.RequestException as e:
            error_msg = f"Error fetching voices from ElevenLabs API: {str(e)}"
            logger.error(error_msg)
            raise Exception(error_msg)