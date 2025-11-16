import requests
import os
import time
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# API base URL
BASE_URL = "http://localhost:8000/api/v1"

def test_generate_audio():
    """
    Test the generate-audio endpoint
    """
    print("\n=== Testing Generate Audio Endpoint ===")
    
    # Sample text to convert to speech
    text = "Hello, this is a test of the VoiceCast API. This text will be converted to speech using the ElevenLabs API."
    
    # Get available voices
    try:
        print("Fetching available voices...")
        response = requests.get(f"{BASE_URL}/voices")
        response.raise_for_status()
        voices = response.json().get("voices", [])
        
        if not voices:
            print("No voices available. Please check your ElevenLabs API key.")
            return None
        
        # Use the first voice
        voice_id = voices[0]["voice_id"]
        voice_name = voices[0]["name"]
        print(f"Using voice: {voice_name} (ID: {voice_id})")
        
    except requests.exceptions.RequestException as e:
        print(f"Error fetching voices: {str(e)}")
        return None
    
    # Generate audio
    try:
        print("\nGenerating audio...")
        payload = {
            "text": text,
            "voice_id": voice_id
        }
        
        response = requests.post(f"{BASE_URL}/generate-audio", json=payload)
        response.raise_for_status()
        
        audio_id = response.json().get("audio_id")
        print(f"Audio generated successfully! Audio ID: {audio_id}")
        
        return audio_id
    
    except requests.exceptions.RequestException as e:
        print(f"Error generating audio: {str(e)}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Response: {e.response.text}")
        return None

def test_download_audio(audio_id):
    """
    Test the download endpoint
    """
    if not audio_id:
        return
    
    print("\n=== Testing Download Audio Endpoint ===")
    
    # Download URL
    download_url = f"{BASE_URL}/download/{audio_id}"
    print(f"Download URL: {download_url}")
    
    # Stream the audio
    try:
        print("Downloading audio...")
        response = requests.get(download_url, stream=True)
        response.raise_for_status()
        
        # Save to file
        output_dir = "./test_output"
        os.makedirs(output_dir, exist_ok=True)
        output_file = f"{output_dir}/test_audio_{audio_id}.mp3"
        
        with open(output_file, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print(f"Audio downloaded successfully to {output_file}")
        
        return output_file
    
    except requests.exceptions.RequestException as e:
        print(f"Error downloading audio: {str(e)}")
        return None

def test_delete_audio(audio_id):
    """
    Test the delete endpoint
    """
    if not audio_id:
        return
    
    print("\n=== Testing Delete Audio Endpoint ===")
    
    # Delete the audio
    try:
        print(f"Deleting audio with ID: {audio_id}...")
        response = requests.delete(f"{BASE_URL}/audio/{audio_id}")
        response.raise_for_status()
        
        print("Audio deleted successfully!")
        return True
    
    except requests.exceptions.RequestException as e:
        print(f"Error deleting audio: {str(e)}")
        return False

def main():
    print("VoiceCast API Test Script")
    print("=========================")
    
    # Check if the server is running
    try:
        response = requests.get("http://localhost:8000/health")
        response.raise_for_status()
        print("Server is running!")
    except requests.exceptions.RequestException:
        print("Error: Server is not running. Please start the server first.")
        return
    
    # Test generate audio
    audio_id = test_generate_audio()
    
    if audio_id:
        # Wait a moment to ensure the file is ready
        time.sleep(1)
        
        # Test download audio
        output_file = test_download_audio(audio_id)
        
        if output_file:
            print(f"\nTest completed successfully!")
            print(f"Audio file saved to: {output_file}")
            
            # Ask if user wants to delete the audio
            delete = input("\nDo you want to delete the audio file? (y/n): ").lower() == 'y'
            
            if delete:
                test_delete_audio(audio_id)
        else:
            print("\nTest failed at download stage.")
    else:
        print("\nTest failed at generation stage.")

if __name__ == "__main__":
    main()