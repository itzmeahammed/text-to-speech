# VoiceCast Backend

This is the backend service for VoiceCast, a text-to-speech application that converts blog content to podcast audio using the ElevenLabs API.

## Features

- **Text-to-Speech Conversion**: Convert text to natural-sounding speech using ElevenLabs API
- **Audio Storage**: Store generated audio files locally or in AWS S3
- **Audio Metadata**: Optional MongoDB integration for storing audio metadata
- **API Endpoints**:
  - `POST /api/v1/generate-audio`: Generate audio from text
  - `GET /api/v1/download/{audio_id}`: Stream or download generated audio
  - `GET /api/v1/voices`: Get available voices from ElevenLabs
  - `DELETE /api/v1/audio/{audio_id}`: Delete audio file and metadata

## Prerequisites

- Python 3.8 or higher
- ElevenLabs API key
- (Optional) MongoDB instance
- (Optional) AWS S3 bucket

## Installation

1. Clone the repository

2. Create a virtual environment:
   ```bash
   python -m venv venv
   ```

3. Activate the virtual environment:
   - Windows:
     ```bash
     venv\Scripts\activate
     ```
   - macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

5. Create a `.env` file based on `.env.example` and add your configuration:
   ```bash
   cp .env.example .env
   ```

   Edit the `.env` file and add your ElevenLabs API key and other settings.

## Configuration

The application can be configured using environment variables or a `.env` file. See `.env.example` for available options.

Key configuration options:

- `ELEVENLABS_API_KEY`: Your ElevenLabs API key (required)
- `STORAGE_TYPE`: Storage type (`local` or `s3`)
- `MONGODB_URI`: MongoDB connection URI (optional)
- AWS S3 credentials (if using S3 storage)

## Running the Application

1. Start the server:
   ```bash
   python run.py
   ```

2. The API will be available at `http://localhost:8000`

## API Documentation

Once the server is running, you can access the API documentation at:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Integration with Frontend

The frontend can integrate with this backend using the following endpoints:

1. **Generate Audio**:
   ```javascript
   // Using Axios
   const response = await axios.post('http://localhost:8000/api/v1/generate-audio', {
     text: 'Your blog content here',
     voice_id: 'selected_voice_id',
     voice_settings: {
       stability: 0.5,
       similarity_boost: 0.5
     }
   });
   
   const audioId = response.data.audio_id;
   ```

2. **Download/Stream Audio**:
   ```javascript
   // Direct link to audio file
   const audioUrl = `http://localhost:8000/api/v1/download/${audioId}`;
   
   // Play in audio element
   audioElement.src = audioUrl;
   ```

## License

MIT