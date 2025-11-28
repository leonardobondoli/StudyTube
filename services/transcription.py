"""
OpenAI Whisper transcription service.
Transcribes audio files to text using OpenAI's Whisper API.
Supports multiple languages with automatic language detection.
"""

import os
import subprocess
import tempfile
from openai import OpenAI
from typing import Optional


def compress_audio_if_needed(audio_file_path: str, max_size_mb: float = 25.0) -> str:
    """
    Compress audio file if it exceeds the maximum size.
    Uses ffmpeg to re-encode at a lower bitrate.
    
    Args:
        audio_file_path: Path to the original audio file
        max_size_mb: Maximum file size in MB
        
    Returns:
        Path to the audio file (original if no compression needed, compressed otherwise)
    """
    file_size_mb = os.path.getsize(audio_file_path) / (1024 * 1024)
    
    if file_size_mb <= max_size_mb:
        return audio_file_path  # No compression needed
    
    # Create a temporary file for the compressed audio
    temp_dir = tempfile.gettempdir()
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.m4a', dir=temp_dir)
    temp_file.close()
    compressed_path = temp_file.name
    
    try:
        # Use ffmpeg to compress the audio
        # Start with 128kbps, if still too large, try 96kbps
        bitrates = [128, 96, 64]
        
        for bitrate in bitrates:
            # Re-encode audio at lower bitrate
            cmd = [
                'ffmpeg',
                '-i', audio_file_path,
                '-acodec', 'aac',
                '-ab', f'{bitrate}k',
                '-ar', '44100',
                '-y',  # Overwrite output file
                compressed_path
            ]
            
            # Run ffmpeg (suppress output)
            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=True
            )
            
            # Check if compressed file is small enough
            compressed_size_mb = os.path.getsize(compressed_path) / (1024 * 1024)
            if compressed_size_mb <= max_size_mb:
                return compressed_path  # Successfully compressed
        
        # If still too large even at lowest bitrate, return the most compressed version
        return compressed_path
        
    except subprocess.CalledProcessError as e:
        # If ffmpeg fails, return original file and let Whisper handle the error
        if os.path.exists(compressed_path):
            os.unlink(compressed_path)
        return audio_file_path
    except Exception:
        # If anything else fails, return original file
        if os.path.exists(compressed_path):
            os.unlink(compressed_path)
        return audio_file_path


def transcribe_audio(audio_file_path: str, api_key: Optional[str] = None) -> str:
    """
    Transcribe an audio file using OpenAI's Whisper API.
    Automatically detects the language of the audio.
    Automatically compresses audio if it exceeds 25 MB.
    
    Args:
        audio_file_path: Path to the audio file
        api_key: OpenAI API key (if None, uses OPENAI_API_KEY env var)
        
    Returns:
        Full transcript text in the detected language
        
    Raises:
        Exception: If transcription fails (API error, file not found, etc.)
    """
    if not os.path.exists(audio_file_path):
        raise Exception(f"Audio file not found: {audio_file_path}")
    
    # Initialize OpenAI client with timeout
    if api_key:
        client = OpenAI(api_key=api_key, timeout=300.0)  # 5 minute timeout
    else:
        client = OpenAI(timeout=300.0)  # Uses OPENAI_API_KEY from environment, 5 minute timeout
    
    # Compress audio if it's too large
    original_size_mb = os.path.getsize(audio_file_path) / (1024 * 1024)
    audio_to_transcribe = compress_audio_if_needed(audio_file_path)
    compressed_size_mb = os.path.getsize(audio_to_transcribe) / (1024 * 1024)
    
    # Track if we created a compressed file (so we can clean it up)
    compressed_file_created = (audio_to_transcribe != audio_file_path)
    
    try:
        # Final check - if still too large after compression, raise error
        if compressed_size_mb > 25:
            raise Exception(f"Audio file is too large ({compressed_size_mb:.1f} MB after compression). Maximum size is 25 MB for Whisper API. The video may be too long.")
        
        # Open the audio file and send to Whisper API
        # Whisper automatically detects the language - no need to specify
        with open(audio_to_transcribe, 'rb') as audio_file:
            transcript = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                # language parameter removed - Whisper auto-detects language
                response_format="text"
            )
        
        return transcript
        
    except Exception as e:
        error_msg = str(e)
        if 'api_key' in error_msg.lower() or 'authentication' in error_msg.lower():
            raise Exception("OpenAI API key is missing or invalid. Please check your .env file.")
        elif 'rate limit' in error_msg.lower():
            raise Exception("OpenAI API rate limit exceeded. Please wait a moment and try again.")
        else:
            raise Exception(f"Transcription failed: {error_msg}")
    finally:
        # Clean up compressed file if we created one
        if compressed_file_created and os.path.exists(audio_to_transcribe):
            try:
                os.unlink(audio_to_transcribe)
            except:
                pass

