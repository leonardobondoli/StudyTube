"""
Test script for transcription service with multiple languages.
This script tests the transcription functionality without requiring actual audio files.
"""

import os
from dotenv import load_dotenv
from services.transcription import transcribe_audio
from services.youtube_downloader import download_audio

# Load environment variables
load_dotenv()

def test_transcription_languages():
    """
    Test transcription with videos in different languages.
    Note: This requires actual YouTube URLs and API calls.
    """
    
    # Test videos in different languages (you can replace these with actual URLs)
    test_videos = {
        "English": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",  # Replace with actual English video
        "Italian": "https://www.youtube.com/watch?v=EXAMPLE_ITALIAN",  # Replace with actual Italian video
        "Spanish": "https://www.youtube.com/watch?v=EXAMPLE_SPANISH",  # Replace with actual Spanish video
        "French": "https://www.youtube.com/watch?v=EXAMPLE_FRENCH",  # Replace with actual French video
        "Portuguese": "https://www.youtube.com/watch?v=EXAMPLE_PORTUGUESE",  # Replace with actual Portuguese video
    }
    
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ Error: OPENAI_API_KEY not found in environment variables")
        return
    
    print("🧪 Testing Transcription Service with Multiple Languages\n")
    print("=" * 60)
    
    for language, url in test_videos.items():
        if "EXAMPLE" in url:
            print(f"\n⏭️  Skipping {language} (placeholder URL)")
            continue
            
        print(f"\n📹 Testing {language} video...")
        print(f"   URL: {url}")
        
        try:
            # Step 1: Download audio
            print("   📥 Downloading audio...")
            audio_path, video_title = download_audio(url)
            print(f"   ✓ Downloaded: {video_title}")
            
            # Step 2: Transcribe
            print("   🎤 Transcribing...")
            transcript = transcribe_audio(audio_path, api_key)
            
            # Analyze transcript
            transcript_length = len(transcript)
            word_count = len(transcript.split())
            first_100_chars = transcript[:100] if transcript_length > 100 else transcript
            
            print(f"   ✓ Transcription successful!")
            print(f"   📊 Stats:")
            print(f"      - Length: {transcript_length} characters")
            print(f"      - Words: {word_count}")
            print(f"      - Preview: {first_100_chars}...")
            
            # Check for potential issues
            issues = []
            if transcript_length < 50:
                issues.append("⚠️  Very short transcript (might be incomplete)")
            if "[" in transcript and "]" in transcript:
                issues.append("⚠️  Contains brackets (might have transcription artifacts)")
            if transcript.count(" ") < 10:
                issues.append("⚠️  Very few spaces (might not be properly transcribed)")
            
            if issues:
                print(f"   ⚠️  Potential issues:")
                for issue in issues:
                    print(f"      {issue}")
            else:
                print(f"   ✅ No obvious issues detected")
            
            # Clean up
            if os.path.exists(audio_path):
                os.unlink(audio_path)
                print(f"   🗑️  Cleaned up audio file")
            
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
        
        print("-" * 60)
    
    print("\n✅ Testing complete!")


def test_transcription_code_review():
    """
    Review the transcription code for potential issues.
    """
    print("\n🔍 Code Review: Transcription Service\n")
    print("=" * 60)
    
    issues_found = []
    
    # Check 1: Language parameter
    print("1. Checking language parameter...")
    with open("services/transcription.py", "r") as f:
        content = f.read()
        if 'language="en"' in content:
            issues_found.append("❌ Language is still forced to English")
            print("   ❌ Language parameter is still set to 'en'")
        elif 'language=' in content:
            issues_found.append("⚠️  Language parameter exists but value unclear")
            print("   ⚠️  Language parameter found (check value)")
        else:
            print("   ✅ No language restriction (auto-detection enabled)")
    
    # Check 2: Error handling
    print("\n2. Checking error handling...")
    if "Exception" in content and "transcription failed" in content.lower():
        print("   ✅ Error handling present")
    else:
        issues_found.append("⚠️  Error handling might be incomplete")
        print("   ⚠️  Check error handling")
    
    # Check 3: File cleanup
    print("\n3. Checking file handling...")
    if "os.path.exists" in content:
        print("   ✅ File existence check present")
    else:
        issues_found.append("⚠️  No file existence check")
        print("   ⚠️  No file existence check found")
    
    # Summary
    print("\n" + "=" * 60)
    if issues_found:
        print("⚠️  Issues found:")
        for issue in issues_found:
            print(f"   {issue}")
    else:
        print("✅ No obvious code issues detected")
    
    return issues_found


if __name__ == "__main__":
    print("🧪 Transcription Service Test Suite\n")
    
    # First, do a code review
    issues = test_transcription_code_review()
    
    # Then test with actual videos (commented out by default)
    print("\n" + "=" * 60)
    print("\n💡 To test with actual videos:")
    print("   1. Update the test_videos dictionary with real YouTube URLs")
    print("   2. Uncomment the line below")
    print("   3. Run: python test_transcription.py\n")
    
    # Uncomment the line below to run actual tests (requires API key and real video URLs)
    # test_transcription_languages()

