import os
from pathlib import Path

def setup():
    """
    Set up the necessary directories for the VoiceCast backend
    """
    print("Setting up VoiceCast backend...")
    
    # Create audio files directory
    audio_dir = Path("./audio_files")
    audio_dir.mkdir(exist_ok=True)
    print(f"Created directory: {audio_dir}")
    
    # Create test output directory
    test_output_dir = Path("./test_output")
    test_output_dir.mkdir(exist_ok=True)
    print(f"Created directory: {test_output_dir}")
    
    # Create logs directory
    logs_dir = Path("./logs")
    logs_dir.mkdir(exist_ok=True)
    print(f"Created directory: {logs_dir}")
    
    # Check if .env file exists
    env_file = Path("./.env")
    if not env_file.exists():
        print("\nWARNING: .env file not found!")
        print("Please create a .env file based on .env.example and add your ElevenLabs API key.")
    
    print("\nSetup complete!")
    print("Run 'python run.py' to start the server.")

if __name__ == "__main__":
    setup()