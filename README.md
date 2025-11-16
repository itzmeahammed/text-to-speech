# VoiceCast - Text-to-Speech Application

A modern web application that converts text and blog content into natural-sounding audio using AI-powered text-to-speech technology.

## Project Structure

```
text-to-speech/
├── src/                          # Frontend React/TypeScript source
│   ├── components/              # Reusable React components
│   ├── context/                 # React context for state management
│   ├── services/                # API service layer
│   ├── App.tsx                  # Main app component
│   └── main.tsx                 # Entry point
├── voicecast-backend/           # Python FastAPI backend
│   ├── app/                     # FastAPI application
│   ├── requirements.txt         # Python dependencies
│   ├── run.py                   # Backend entry point
│   └── README.md                # Backend documentation
├── package.json                 # Frontend dependencies
├── vite.config.ts              # Vite configuration
├── tailwind.config.js          # Tailwind CSS configuration
└── tsconfig.json               # TypeScript configuration
```

## Features

### Frontend
- **Modern UI**: Built with React 18, TypeScript, and Tailwind CSS
- **Real-time Voice Selection**: Browse and select from available AI voices
- **Text Input**: Paste or type content for conversion
- **Audio Playback**: Built-in audio player with controls
- **Responsive Design**: Works on desktop and mobile devices
- **Smooth Animations**: Framer Motion for polished interactions

### Backend
- **Text-to-Speech API**: FastAPI-based REST API
- **ElevenLabs Integration**: High-quality voice synthesis
- **Audio Storage**: Local or AWS S3 storage options
- **Metadata Management**: Optional MongoDB integration
- **Voice Management**: Access to multiple AI voices

## Prerequisites

- **Frontend**: Node.js 16+ and npm/yarn
- **Backend**: Python 3.8+
- **API Keys**: ElevenLabs API key (for backend)

## Installation

### Frontend Setup

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

### Backend Setup

```bash
# Navigate to backend directory
cd voicecast-backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env with your API keys

# Start the server
python run.py
```

## Configuration

### Frontend Environment Variables

Create a `.env` file in the root directory:

```env
VITE_API_URL=http://localhost:8000
```

### Backend Environment Variables

See `voicecast-backend/.env.example` for available options:

- `ELEVENLABS_API_KEY`: Your ElevenLabs API key (required)
- `STORAGE_TYPE`: `local` or `s3`
- `MONGODB_URI`: MongoDB connection string (optional)
- AWS S3 credentials (if using S3 storage)

## Usage

1. **Start Backend**:
   ```bash
   cd voicecast-backend
   python run.py
   ```
   Backend runs on `http://localhost:8000`

2. **Start Frontend**:
   ```bash
   npm run dev
   ```
   Frontend runs on `http://localhost:5173`

3. **Use the Application**:
   - Select a voice from the dropdown
   - Enter or paste text content
   - Click "Convert to Speech"
   - Play the generated audio
   - Download if needed

## API Documentation

Once the backend is running, access:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## Available Scripts

### Frontend

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint

### Backend

- `python run.py` - Start FastAPI server
- `python test_api.py` - Run API tests

## Technologies Used

### Frontend
- **React 18** - UI library
- **TypeScript** - Type safety
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **Framer Motion** - Animations
- **Axios** - HTTP client
- **Lucide React** - Icons

### Backend
- **FastAPI** - Web framework
- **Uvicorn** - ASGI server
- **ElevenLabs API** - Text-to-speech
- **MongoDB** - Database (optional)
- **AWS S3** - Storage (optional)
- **Stripe** - Payments (optional)

## Project Features

- ✅ Real-time voice selection
- ✅ Text-to-speech conversion
- ✅ Audio playback and download
- ✅ Multiple storage options
- ✅ Responsive design
- ✅ API documentation
- ✅ Error handling
- ✅ Loading states

## Troubleshooting

### Backend Connection Issues
- Ensure backend is running on `http://localhost:8000`
- Check CORS settings in backend
- Verify API keys in `.env`

### Audio Generation Failures
- Check ElevenLabs API key validity
- Verify text content is not empty
- Check API rate limits

### Frontend Build Issues
- Clear `node_modules` and reinstall: `npm install`
- Clear Vite cache: `rm -rf .vite`

## Contributing

1. Create a feature branch
2. Make your changes
3. Test thoroughly
4. Submit a pull request

## License

MIT License

## Support

For issues or questions, please refer to the backend README or contact the development team.

## Authors

- VoiceCast Development Team

## Changelog

### Version 1.0.0
- Initial release
- Frontend UI implementation
- Backend API setup
- Voice selection and audio generation
