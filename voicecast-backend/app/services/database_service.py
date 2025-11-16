from typing import Dict, Any, List, Optional
import logging
from datetime import datetime
from app.config import settings

logger = logging.getLogger(__name__)

class MongoDBService:
    def __init__(self):
        if not settings.MONGODB_URI:
            logger.warning("MongoDB URI not provided. Database functionality will be limited.")
            self.client = None
            self.db = None
            return
        
        try:
            from pymongo import MongoClient
            self.client = MongoClient(settings.MONGODB_URI)
            self.db = self.client.get_database()
            logger.info("Connected to MongoDB successfully")
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {str(e)}")
            self.client = None
            self.db = None
    
    def is_connected(self) -> bool:
        """
        Check if connected to MongoDB
        
        Returns:
            bool: True if connected, False otherwise
        """
        return self.db is not None
    
    def save_audio_metadata(self, audio_id: str, text: str, voice_id: str, file_path: str, user_id: Optional[str] = None) -> Optional[str]:
        """
        Save audio metadata to MongoDB
        
        Args:
            audio_id (str): Unique audio ID
            text (str): Original text content
            voice_id (str): Voice ID used for generation
            file_path (str): Path to the audio file
            user_id (Optional[str]): User ID if authenticated
            
        Returns:
            Optional[str]: ID of the inserted document or None if failed
        """
        if not self.is_connected():
            logger.warning("Cannot save audio metadata: Not connected to MongoDB")
            return None
        
        try:
            audio_collection = self.db.audio
            
            document = {
                "audio_id": audio_id,
                "text": text,
                "voice_id": voice_id,
                "file_path": file_path,
                "created_at": datetime.utcnow(),
                "status": "completed",
                "user_id": user_id
            }
            
            result = audio_collection.insert_one(document)
            logger.info(f"Saved audio metadata with ID: {result.inserted_id}")
            
            return str(result.inserted_id)
        except Exception as e:
            logger.error(f"Error saving audio metadata: {str(e)}")
            return None
    
    def get_audio_metadata(self, audio_id: str) -> Optional[Dict[str, Any]]:
        """
        Get audio metadata by audio ID
        
        Args:
            audio_id (str): Unique audio ID
            
        Returns:
            Optional[Dict[str, Any]]: Audio metadata or None if not found
        """
        if not self.is_connected():
            logger.warning("Cannot get audio metadata: Not connected to MongoDB")
            return None
        
        try:
            audio_collection = self.db.audio
            document = audio_collection.find_one({"audio_id": audio_id})
            
            if document:
                # Convert ObjectId to string for JSON serialization
                document["_id"] = str(document["_id"])
                return document
            
            return None
        except Exception as e:
            logger.error(f"Error getting audio metadata: {str(e)}")
            return None
    
    def get_user_audio_history(self, user_id: str, limit: int = 10, skip: int = 0) -> List[Dict[str, Any]]:
        """
        Get audio history for a user
        
        Args:
            user_id (str): User ID
            limit (int): Maximum number of records to return
            skip (int): Number of records to skip
            
        Returns:
            List[Dict[str, Any]]: List of audio metadata
        """
        if not self.is_connected():
            logger.warning("Cannot get user audio history: Not connected to MongoDB")
            return []
        
        try:
            audio_collection = self.db.audio
            cursor = audio_collection.find(
                {"user_id": user_id},
                sort=[("created_at", -1)],
                limit=limit,
                skip=skip
            )
            
            result = []
            for document in cursor:
                document["_id"] = str(document["_id"])
                result.append(document)
            
            return result
        except Exception as e:
            logger.error(f"Error getting user audio history: {str(e)}")
            return []
    
    def delete_audio_metadata(self, audio_id: str) -> bool:
        """
        Delete audio metadata by audio ID
        
        Args:
            audio_id (str): Unique audio ID
            
        Returns:
            bool: True if deleted successfully, False otherwise
        """
        if not self.is_connected():
            logger.warning("Cannot delete audio metadata: Not connected to MongoDB")
            return False
        
        try:
            audio_collection = self.db.audio
            result = audio_collection.delete_one({"audio_id": audio_id})
            
            if result.deleted_count > 0:
                logger.info(f"Deleted audio metadata for audio_id: {audio_id}")
                return True
            else:
                logger.warning(f"No audio metadata found for deletion with audio_id: {audio_id}")
                return False
        except Exception as e:
            logger.error(f"Error deleting audio metadata: {str(e)}")
            return False


# Create a singleton instance
database_service = MongoDBService()