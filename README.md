# YouTube to PDF Summarizer

A Streamlit web application that downloads YouTube videos, transcribes them using OpenAI Whisper, and generates custom AI-powered summaries that can be exported as PDFs. Perfect for students and professionals who want to quickly understand and take notes from YouTube content.

## Features

- 🎥 Download audio from any YouTube video
- 🎤 Automatic transcription using OpenAI Whisper
- 🤖 Custom AI summaries with multiple output formats:
  - Short Summary (1-2 paragraphs)
  - Key Ideas (bullet points)
  - Timeline/Chapters with timestamps
  - Action Items
  - Quiz Questions/Flashcards
- 📝 Additional custom instructions support
- 📄 Export summaries as PDF
- 🎨 Clean, user-friendly interface

## Prerequisites

- **Python 3.8 or higher** (Python 3.9+ recommended)
- An **OpenAI API key** (get one at https://platform.openai.com/api-keys)
- **FFmpeg** (required by yt-dlp for audio processing)
  - macOS: `brew install ffmpeg`
  - Linux: `sudo apt-get install ffmpeg` or `sudo yum install ffmpeg`
  - Windows: Download from https://ffmpeg.org/download.html

## Setup Instructions

### 1. Clone or Download the Project

If you have the project in a folder, navigate to it:

```bash
cd "path/to/{PROJECT 2} YOUTUBE TO PDF"
```

### 2. Create a Virtual Environment

It's recommended to use a virtual environment to keep dependencies isolated:

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- `streamlit` - Web framework
- `yt-dlp` - YouTube audio downloader
- `openai` - OpenAI API client
- `python-dotenv` - Environment variable management
- `reportlab` - PDF generation

### 4. Set Up Environment Variables

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Open `.env` in a text editor and add your OpenAI API key:
   ```
   OPENAI_API_KEY=sk-your-api-key-here
   ```

   **Important:** Never share your `.env` file or commit it to version control. It's already in `.gitignore`.

### 5. Run the Application

```bash
streamlit run app.py
```

The app will start and you should see output like:
```
You can now view your Streamlit app in your browser.

Local URL: http://localhost:8501
Network URL: http://192.168.x.x:8501
```

Open the Local URL in your web browser.

## How to Use

1. **Paste a YouTube URL**
   - Copy any YouTube video URL (e.g., `https://www.youtube.com/watch?v=...`)
   - Paste it into the "YouTube URL" field

2. **Select Output Types**
   - Choose which types of summaries you want:
     - Short Summary
     - Key Ideas
     - Timeline
     - Action Items
     - Quiz Questions
   - You can select multiple options

3. **Add Optional Instructions** (optional)
   - Type any specific instructions, such as:
     - "Focus on key arguments"
     - "Ignore sponsor segments"
     - "Make it usable as exam notes"
     - "Emphasize practical examples"

4. **Click "Process Video"**
   - The app will:
     - Download the audio from YouTube
     - Transcribe it using OpenAI Whisper
     - Generate a custom summary based on your selections
   - This may take a few minutes depending on video length

5. **Review and Download**
   - The summary will appear in the Results section
   - Click "Download as PDF" to save it as a PDF file
   - Optionally expand "Show full transcript" to see the raw transcription

## Notes and Limitations

- **API Costs**: This app uses OpenAI's API, which charges based on usage:
  - Whisper transcription: ~$0.006 per minute of audio
  - GPT-4o-mini: ~$0.15 per 1M input tokens, ~$0.60 per 1M output tokens
  - Very long videos will cost more and take longer to process

- **Video Length**: 
  - Short videos (< 10 minutes) process quickly
  - Longer videos may take several minutes
  - Very long videos (> 1 hour) may require chunking and multiple API calls

- **Internet Connection**: 
  - Required for downloading videos and API calls
  - YouTube videos must be publicly accessible (not private or region-locked)

- **Temporary Files**: 
  - Audio files are downloaded temporarily and automatically deleted after processing
  - No data is stored permanently on your computer

- **Language**: 
  - Currently supports English only
  - Transcription is forced to English
  - Summaries are generated in English

## Troubleshooting

### "OpenAI API key not found"
- Make sure you created a `.env` file (not just `.env.example`)
- Check that your API key is correctly formatted: `OPENAI_API_KEY=sk-...`
- Restart the Streamlit app after changing `.env`

### "Failed to download video"
- Check that the YouTube URL is correct and the video is publicly accessible
- Some videos may be region-locked or unavailable
- Ensure you have an active internet connection

### "FFmpeg not found"
- Install FFmpeg (see Prerequisites section)
- Make sure FFmpeg is in your system PATH

### "Rate limit exceeded"
- You've made too many API calls too quickly
- Wait a few minutes and try again
- Consider upgrading your OpenAI plan if this happens frequently

### App runs but shows errors
- Make sure all dependencies are installed: `pip install -r requirements.txt`
- Check that you're using Python 3.8 or higher: `python3 --version`
- Try deactivating and reactivating your virtual environment

## Project Structure

```
project_root/
  app.py                      # Main Streamlit application
  services/
    youtube_downloader.py     # YouTube audio download logic
    transcription.py          # OpenAI Whisper transcription
    summarizer.py             # OpenAI chat summarization
    pdf_export.py             # PDF generation utilities
  prompts/
    summary_prompts.py        # Prompt templates
  requirements.txt            # Python dependencies
  .env.example                # Environment variable template
  .env                        # Your API keys (not in git)
  README.md                   # This file
```

## Development

This is a single-user, local-only application. No authentication, database, or persistent storage is required. All processing happens in memory during the session.

## License

This project is for educational purposes. Make sure you comply with YouTube's Terms of Service and OpenAI's Usage Policies when using this application.

