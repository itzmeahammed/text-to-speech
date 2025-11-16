from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import audio, download
from app.config import settings
from app.utils.logging_config import setup_logging
from app.utils.error_handlers import setup_error_handlers
from app.utils.rate_limiter import setup_rate_limiter
from app.utils.file_cleanup import setup_file_cleanup
import logging

# Set up logging
logger = setup_logging()
logger.info("Starting VoiceCast API")

app = FastAPI(
    title="VoiceCast API",
    description="Text-to-speech service for converting blog content to podcast audio",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Set up error handlers
setup_error_handlers(app)

# Set up rate limiter (100 requests per minute)
setup_rate_limiter(app, requests_limit=100, window_seconds=60)

# Include routers
app.include_router(audio.router, prefix="/api/v1", tags=["audio"])
app.include_router(download.router, prefix="/api/v1", tags=["download"])

# Set up file cleanup service (delete files older than 24 hours, check every 60 minutes)
cleanup_service = setup_file_cleanup(max_age_hours=24, check_interval_minutes=60)

@app.get("/")
async def root():
    return {"message": "Welcome to VoiceCast API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.on_event("shutdown")
def shutdown_event():
    """Clean up resources on shutdown"""
    logger.info("Shutting down VoiceCast API")
    if cleanup_service:
        cleanup_service.stop()

if __name__ == "__main__":
    import uvicorn
    logger.info(f"Starting server on {settings.APP_HOST}:{settings.APP_PORT}")
    uvicorn.run(
        "app.main:app", 
        host=settings.APP_HOST, 
        port=settings.APP_PORT,
        reload=settings.DEBUG
    )