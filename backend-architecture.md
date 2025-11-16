# VoiceCast Backend Architecture

## Overview
VoiceCast is a text-to-speech service that converts blog content into podcast-style audio using AI voices. The backend is built with Python using FastAPI framework.

## Project Structure
```
voicecast-backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # Application entry point
│   ├── config.py               # Configuration settings
│   ├── models/                 # Data models
│   │   ├── __init__.py
│   │   └── audio.py            # Audio generation models
│   ├── api/                    # API routes
│   │   ├── __init__.py
│   │   ├── routes/
│   │   │   ├── __init__.py
│   │   │   ├── audio.py        # Audio generation endpoints
│   │   │   └── download.py     # Audio download endpoints
│   │   └── deps.py             # API dependencies
│   ├── core/                   # Core business logic
│   │   ├── __init__.py
│   │   ├── elevenlabs.py       # ElevenLabs API integration
│   │   └── storage.py          # Audio file storage
│   ├── utils/                  # Utility functions
│   │   ├── __init__.py
│   │   └── helpers.py
│   └── database/               # Database integration (MongoDB)
│       ├── __init__.py
│       └── connection.py
├── tests/                      # Unit and integration tests
│   ├── __init__.py
│   ├── test_audio.py
│   └── test_download.py
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables
├── .gitignore
└── README.md
```

## Requirements (requirements.txt)
```
fastapi==0.104.1
uvicorn==0.24.0
python-multipart==0.0.6
requests==2.31.0
python-dotenv==1.0.0
pymongo==4.6.0
boto3==1.33.1
stripe==7.6.0
pydantic==2.5.0
pydantic-settings==2.1.0
```

## Main Application File (app/main.py)
```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import audio, download
from app.config import settings

app = FastAPI(
    title="VoiceCast API",
    description="Text-to-speech service for converting blog content to podcast audio",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(audio.router, prefix="/api/v1", tags=["audio"])
app.include_router(download.router, prefix="/api/v1", tags=["download"])

@app.get("/")
async def root():
    return {"message": "Welcome to VoiceCast API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

## Configuration File (app/config.py)
```python
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # ElevenLabs API
    ELEVENLABS_API_KEY: str
    ELEVENLABS_BASE_URL: str = "https://api.elevenlabs.io/v1"
    
    # Storage
    AUDIO_STORAGE_PATH: str = "./audio_files"
    USE_S3: bool = False
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    AWS_S3_BUCKET: Optional[str] = None
    
    # Database
    MONGODB_URI: Optional[str] = None
    
    # Stripe
    STRIPE_SECRET_KEY: Optional[str] = None
    
    class Config:
        env_file = ".env"

settings = Settings()
```

## ElevenLabs API Integration (app/core/elevenlabs.py)
```python
import requests
from app.config import settings
from typing import Dict, Any
import uuid
import os

class ElevenLabsAPI:
    def __init__(self):
        self.api_key = settings.ELEVENLABS_API_KEY
        self.base_url = settings.ELEVENLABS_BASE_URL
        self.headers = {
            "xi-api-key": self.api_key,
            "Content-Type": "application/json"
        }
    
    def generate_speech(self, text: str, voice_id: str, voice_settings: Dict[str, Any] = None) -> bytes:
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
        
        response = requests.post(url, json=payload, headers=self.headers)
        
        if response.status_code == 200:
            return response.content
        else:
            raise Exception(f"ElevenLabs API error: {response.status_code} - {response.text}")
    
    def get_voices(self) -> Dict[str, Any]:
        """
        Get available voices from ElevenLabs
        
        Returns:
            Dict[str, Any]: Voices data
        """
        url = f"{self.base_url}/voices"
        response = requests.get(url, headers=self.headers)
        
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"ElevenLabs API error: {response.status_code} - {response.text}")
```

## Audio Generation Endpoint (app/api/routes/audio.py)
```python
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from app.core.elevenlabs import ElevenLabsAPI
from app.core.storage import save_audio_file
from app.database.connection import get_db
from typing import Optional
import uuid

router = APIRouter()

class AudioGenerateRequest(BaseModel):
    text: str
    voice_id: str
    voice_settings: Optional[dict] = None

class AudioGenerateResponse(BaseModel):
    audio_id: str
    status: str
    message: str

@router.post("/generate-audio", response_model=AudioGenerateResponse)
async def generate_audio(request: AudioGenerateRequest):
    try:
        # Initialize ElevenLabs API
        elevenlabs = ElevenLabsAPI()
        
        # Generate speech
        audio_data = elevenlabs.generate_speech(
            text=request.text,
            voice_id=request.voice_id,
            voice_settings=request.voice_settings
        )
        
        # Generate unique audio ID
        audio_id = str(uuid.uuid4())
        
        # Save audio file
        file_path = save_audio_file(audio_id, audio_data)
        
        # Save to database (if configured)
        # db = get_db()
        # if db:
        #     db.audios.insert_one({
        #         "audio_id": audio_id,
        #         "text": request.text,
        #         "voice_id": request.voice_id,
        #         "file_path": file_path,
        #         "created_at": datetime.utcnow()
        #     })
        
        return AudioGenerateResponse(
            audio_id=audio_id,
            status="success",
            message="Audio generated successfully"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

## Audio Download Endpoint (app/api/routes/download.py)
```python
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
import os
from app.config import settings

router = APIRouter()

@router.get("/download/{audio_id}")
async def download_audio(audio_id: str):
    try:
        # Construct file path
        file_path = os.path.join(settings.AUDIO_STORAGE_PATH, f"{audio_id}.mp3")
        
        # Check if file exists
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="Audio file not found")
        
        # Return file response
        return FileResponse(
            path=file_path,
            media_type='audio/mpeg',
            filename=f"voicecast-{audio_id}.mp3"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

## Storage Module (app/core/storage.py)
```python
import os
from app.config import settings

def save_audio_file(audio_id: str, audio_data: bytes) -> str:
    """
    Save audio data to file system
    
    Args:
        audio_id (str): Unique identifier for the audio
        audio_data (bytes): Audio data as bytes
        
    Returns:
        str: Path to saved file
    """
    # Create storage directory if it doesn't exist
    os.makedirs(settings.AUDIO_STORAGE_PATH, exist_ok=True)
    
    # Construct file path
    file_path = os.path.join(settings.AUDIO_STORAGE_PATH, f"{audio_id}.mp3")
    
    # Save audio data to file
    with open(file_path, "wb") as f:
        f.write(audio_data)
    
    return file_path

def get_audio_file_path(audio_id: str) -> str:
    """
    Get the file path for an audio file
    
    Args:
        audio_id (str): Unique identifier for the audio
        
    Returns:
        str: Path to audio file
    """
    return os.path.join(settings.AUDIO_STORAGE_PATH, f"{audio_id}.mp3")
```

## API Endpoints

### 1. Generate Audio
- **Endpoint**: `POST /api/v1/generate-audio`
- **Description**: Converts blog text to audio using ElevenLabs API
- **Request Body**:
  ```json
  {
    "text": "string",
    "voice_id": "string",
    "voice_settings": {
      "stability": 0.5,
      "similarity_boost": 0.5
    }
  }
  ```
- **Response**:
  ```json
  {
    "audio_id": "string",
    "status": "string",
    "message": "string"
  }
  ```

### 2. Download Audio
- **Endpoint**: `GET /api/v1/download/{audio_id}`
- **Description**: Streams or downloads the generated MP3 audio
- **Parameters**: 
  - `audio_id` (path): Unique identifier for the audio file
- **Response**: Audio file stream

## Data Flow

```mermaid
graph TD
    A[Frontend Form Submission] --> B{Validate Input}
    B -->|Valid| C[Send to ElevenLabs API]
    B -->|Invalid| D[Return Error]
    C --> E[Receive Audio Stream]
    E --> F[Save Audio File]
    F --> G[Store Metadata in DB]
    G --> H[Return Audio ID]
    H --> I[Frontend Player]
    I --> J[Request Download]
    J --> K[Stream Audio File]
```

## Technology Stack

1. **Framework**: FastAPI
2. **API Integration**: ElevenLabs Text-to-Speech API
3. **Storage**: Local file system (with optional S3 support)
4. **Database**: MongoDB (optional)
5. **Authentication**: JWT (optional)
6. **Payment Processing**: Stripe (optional)

## Core Components

### ElevenLabs Integration
- **Endpoint**: `https://api.elevenlabs.io/v1/text-to-speech/{voice_id}`
- **Headers**: 
  - `xi-api-key`: API Key
  - `Content-Type`: application/json
- **Request Body**:
  ```json
  {
    "text": "string",
    "voice_settings": {
      "stability": 0.5,
      "similarity_boost": 0.5
    }
  }
  ```

### Audio Storage
- **Local Storage**: Files stored in `./audio_files/` directory
- **S3 Storage**: Optional integration with AWS S3 for scalable storage

### Database Schema (MongoDB)
```javascript
// Audio Collection
{
  "_id": ObjectId,
  "audio_id": String,
  "text": String,
  "voice_id": String,
  "file_path": String,
  "created_at": DateTime,
  "status": String,
  "user_id": String (optional)
}
```

## Environment Variables
```env
ELEVENLABS_API_KEY=your_api_key_here
MONGODB_URI=mongodb://localhost:27017/voicecast
AWS_ACCESS_KEY_ID=your_aws_key
AWS_SECRET_ACCESS_KEY=your_aws_secret
AWS_S3_BUCKET=voicecast-audio-files
STRIPE_SECRET_KEY=your_stripe_key
JWT_SECRET_KEY=your_jwt_secret
```

## Deployment Architecture
```mermaid
graph LR
    A[Client] --> B[Load Balancer]
    B --> C[VoiceCast Backend Instances]
    C --> D[ElevenLabs API]
    C --> E[MongoDB]
    C --> F[AWS S3]
    C --> G[Stripe API]