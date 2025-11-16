import os
import time
from pathlib import Path
import logging
from datetime import datetime, timedelta
from app.config import settings
import threading

logger = logging.getLogger(__name__)

class FileCleanupService:
    """
    Service to periodically clean up old audio files
    """
    def __init__(self, directory: str, max_age_hours: int = 24, check_interval_minutes: int = 60):
        """
        Initialize file cleanup service
        
        Args:
            directory (str): Directory to clean up
            max_age_hours (int): Maximum age of files in hours before deletion
            check_interval_minutes (int): Interval between cleanup checks in minutes
        """
        self.directory = Path(directory)
        self.max_age_seconds = max_age_hours * 3600
        self.check_interval_seconds = check_interval_minutes * 60
        self.running = False
        self.thread = None
    
    def start(self):
        """
        Start the cleanup service in a background thread
        """
        if self.running:
            logger.warning("File cleanup service is already running")
            return
        
        self.running = True
        self.thread = threading.Thread(target=self._cleanup_loop, daemon=True)
        self.thread.start()
        logger.info(f"Started file cleanup service for directory: {self.directory}")
    
    def stop(self):
        """
        Stop the cleanup service
        """
        self.running = False
        if self.thread:
            self.thread.join(timeout=1.0)
            logger.info("Stopped file cleanup service")
    
    def _cleanup_loop(self):
        """
        Main cleanup loop that runs in the background thread
        """
        while self.running:
            try:
                self._cleanup_files()
            except Exception as e:
                logger.error(f"Error in file cleanup: {str(e)}")
            
            # Sleep for the check interval
            for _ in range(self.check_interval_seconds):
                if not self.running:
                    break
                time.sleep(1)
    
    def _cleanup_files(self):
        """
        Clean up old files in the directory
        """
        if not self.directory.exists():
            logger.warning(f"Directory does not exist: {self.directory}")
            return
        
        current_time = time.time()
        file_count = 0
        
        for file_path in self.directory.glob("*.mp3"):
            if not file_path.is_file():
                continue
            
            # Get file modification time
            file_mtime = file_path.stat().st_mtime
            file_age = current_time - file_mtime
            
            # If file is older than max age, delete it
            if file_age > self.max_age_seconds:
                try:
                    file_path.unlink()
                    file_count += 1
                    logger.info(f"Deleted old file: {file_path}")
                except Exception as e:
                    logger.error(f"Error deleting file {file_path}: {str(e)}")
        
        if file_count > 0:
            logger.info(f"Cleaned up {file_count} old files")


def setup_file_cleanup(max_age_hours: int = 24, check_interval_minutes: int = 60):
    """
    Set up file cleanup service for the audio files directory
    
    Args:
        max_age_hours (int): Maximum age of files in hours before deletion
        check_interval_minutes (int): Interval between cleanup checks in minutes
        
    Returns:
        FileCleanupService: File cleanup service instance
    """
    if settings.STORAGE_TYPE.lower() == "local":
        cleanup_service = FileCleanupService(
            directory=settings.LOCAL_STORAGE_PATH,
            max_age_hours=max_age_hours,
            check_interval_minutes=check_interval_minutes
        )
        cleanup_service.start()
        return cleanup_service
    
    return None