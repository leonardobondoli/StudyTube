"""
StudyTube - Main Streamlit Application
A single-page app that extracts YouTube captions and generates custom AI summaries.
"""

import os
import re
import streamlit as st
from dotenv import load_dotenv
from services.youtube_downloader import extract_transcript
from services.summarizer import generate_summary
from services.pdf_export import generate_pdf

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="StudyTube",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #2c3e50;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #5a6c7d;
        margin-bottom: 2rem;
    }
    .section-header {
        font-size: 1.3rem;
        font-weight: 600;
        color: #34495e;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid #ecf0f1;
    }
    .stButton>button {
        background-color: #3498db;
        color: white;
        font-weight: 600;
        border-radius: 5px;
        padding: 0.5rem 2rem;
        border: none;
    }
    .stButton>button:hover {
        background-color: #2980b9;
    }
    details {
        margin: 1rem 0;
        padding: 0.75rem;
        background-color: #f8f9fa;
        border: 1px solid #dee2e6;
        border-radius: 5px;
    }
    details summary {
        cursor: pointer;
        font-weight: 600;
        color: #2c3e50;
        padding: 0.5rem;
        user-select: none;
    }
    details summary:hover {
        background-color: #e9ecef;
        border-radius: 3px;
    }
    details[open] summary {
        border-bottom: 1px solid #dee2e6;
        margin-bottom: 0.5rem;
        padding-bottom: 0.5rem;
    }
    details > div {
        padding: 0.5rem;
        color: #5a6c7d;
        margin-left: 1rem;
    }
    </style>
""", unsafe_allow_html=True)


def main():
    """Main application function."""
    
    # Header section - centered
    st.markdown("<h1 style='text-align: center; font-size: 2.5rem; font-weight: 700; color: #2c3e50; margin-bottom: 0.5rem;'>📝 StudyTube</h1>", unsafe_allow_html=True)
    st.markdown(
        "<p style='text-align: center; color: #5a6c7d; font-size: 1.1rem; margin-bottom: 2rem;'>Paste a YouTube URL or transcript to get a custom AI summary. Perfect for study notes and quick understanding.</p>",
        unsafe_allow_html=True
    )
    st.write("")  # Spacer
    
    # Initialize session state
    if 'summary_result' not in st.session_state:
        st.session_state.summary_result = None
    if 'video_title' not in st.session_state:
        st.session_state.video_title = None
    if 'transcript' not in st.session_state:
        st.session_state.transcript = None
    if 'processed_url' not in st.session_state:
        st.session_state.processed_url = None
    if 'last_output_types' not in st.session_state:
        st.session_state.last_output_types = None
    
    # Input section - framed in a bordered container
    with st.container(border=True):
        st.markdown("### 📥 Input")
        
        # Input method selection
        input_method = st.radio(
            "Choose input method:",
            ["YouTube URL", "Paste Transcript"],
            horizontal=True,
            label_visibility="collapsed",
            help="Select whether to provide a YouTube URL or paste the transcript directly"
        )
        
        st.write("")  # Spacer
        
        youtube_url = None
        pasted_transcript = None
        
        if input_method == "YouTube URL":
            youtube_url = st.text_input(
                "YouTube URL",
                placeholder="https://www.youtube.com/watch?v=...",
                help="Paste the full YouTube video URL here"
            )
            
            # Show thumbnail if valid URL is entered
            if youtube_url:
                # Extract video ID from URL
                video_id_match = re.search(r'(?:youtube\.com/watch\?v=|youtu\.be/)([a-zA-Z0-9_-]{11})', youtube_url)
                if video_id_match:
                    video_id = video_id_match.group(1)
                    thumbnail_url = f"https://img.youtube.com/vi/{video_id}/maxresdefault.jpg"
                    
                    # Display thumbnail in a column layout
                    thumb_col1, thumb_col2 = st.columns([1, 2])
                    with thumb_col1:
                        try:
                            st.image(thumbnail_url, caption="Video Thumbnail", use_container_width=True)
                        except:
                            # Fallback to lower quality if maxresdefault fails
                            try:
                                fallback_url = f"https://img.youtube.com/vi/{video_id}/hqdefault.jpg"
                                st.image(fallback_url, caption="Video Thumbnail", use_container_width=True)
                            except:
                                st.write("")  # If both fail, just leave empty
                    with thumb_col2:
                        st.write("")  # Spacing
        else:  # Paste Transcript
            pasted_transcript = st.text_area(
                "Paste Transcript",
                placeholder="Paste your transcript text here...",
                height=200,
                help="Paste the video transcript text directly into this field"
            )
            
            if pasted_transcript and pasted_transcript.strip():
                st.success(f"✓ Transcript pasted ({len(pasted_transcript.strip())} characters)")
        
        st.write("")  # Spacer
        
        # Initialize default values
        output_types = ["Short Summary"]
        additional_instructions = ""
        
        # Configuration in expander to keep UI clean
        with st.expander("⚙️ Output Configuration (Optional)", expanded=False):
            # Use columns to save vertical space
            config_col1, config_col2 = st.columns(2)
            
            with config_col1:
                st.markdown("**Select desired outputs:**")
                output_types = st.multiselect(
                    "Output Types",
                    options=["Short Summary", "Detailed Summary", "Quiz Questions", "Key Statistics"],
                    default=["Short Summary"],
                    label_visibility="collapsed",
                    help="Choose which types of summaries you want to generate"
                )
            
            with config_col2:
                additional_instructions = st.text_area(
                    "Additional instructions (optional)",
                    placeholder="e.g., 'Focus on key arguments', 'Ignore sponsor segments', 'Make it usable as exam notes'",
                    height=100,
                    help="Add any specific instructions for the AI summarizer"
                )
        
        st.write("")  # Spacer
        
        # Check if we already have a transcript for this URL (for YouTube URLs)
        has_existing_transcript = False
        if input_method == "YouTube URL" and youtube_url:
            if (st.session_state.transcript and 
                st.session_state.processed_url == youtube_url):
                has_existing_transcript = True
                st.info("ℹ️ You already have a transcript for this video. You can regenerate the summary with different settings below, or process again to re-download.")
        
        # Process button - full width inside container
        if input_method == "YouTube URL":
            if has_existing_transcript:
                button_label = "🔄 Re-process Video (Re-download & Transcribe)"
            else:
                button_label = "🚀 Process Video"
        else:
            button_label = "🚀 Generate Summary"
        process_button = st.button(button_label, type="primary", use_container_width=True)
        
        # Regenerate summary section (if transcript exists) - inside the same input box
        if st.session_state.transcript and not process_button:
            st.markdown("---")
            st.markdown("### 🔄 Regenerate Summary")
            st.markdown("**You already have a transcript. Generate a new summary with different settings without re-processing:**")
            
            regen_col1, regen_col2 = st.columns(2)
            
            with regen_col1:
                regen_output_types = st.multiselect(
                    "Select desired outputs:",
                    options=["Short Summary", "Detailed Summary", "Quiz Questions", "Key Statistics"],
                    default=st.session_state.last_output_types or ["Short Summary"],
                    label_visibility="collapsed",
                    help="Choose which types of summaries you want to generate"
                )
            
            with regen_col2:
                regen_instructions = st.text_area(
                    "Additional instructions (optional):",
                    placeholder="e.g., 'Focus on key arguments', 'Make it usable as exam notes'",
                    height=100,
                    help="Add any specific instructions for the AI summarizer"
                )
            
            regenerate_button = st.button("🔄 Regenerate Summary", type="primary", use_container_width=True)
            
            if regenerate_button:
                if not regen_output_types:
                    st.error("Please select at least one output type.")
                else:
                    # Check for API key
                    api_key = os.getenv("OPENAI_API_KEY")
                    if not api_key:
                        st.error("OpenAI API key not found. Please check your .env file.")
                    else:
                        try:
                            with st.spinner("🤖 Generating new summary..."):
                                summary = generate_summary(
                                    st.session_state.transcript,
                                    regen_output_types,
                                    regen_instructions,
                                    api_key,
                                    "English"  # Always use English
                                )
                                st.session_state.summary_result = summary
                                st.session_state.last_output_types = regen_output_types
                                st.success("✓ New summary generated successfully!")
                                st.rerun()
                        except Exception as e:
                            st.error(f"❌ Error: {str(e)}")
    
    # Processing logic
    if process_button:
        # Validate inputs
        if input_method == "YouTube URL":
            if not youtube_url:
                st.error("Please enter a YouTube URL.")
                return
        else:  # Paste Transcript
            if not pasted_transcript or not pasted_transcript.strip():
                st.error("Please paste a transcript.")
                return
        
        if not output_types:
            st.error("Please select at least one output type.")
            return
        
        # Check for API key
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            st.error("OpenAI API key not found. Please check your .env file.")
            return
        
        # Process based on input method
        transcript = None
        
        try:
            if input_method == "YouTube URL":
                # Extract YouTube transcript (manual captions preferred, auto-generated as fallback)
                with st.spinner("📝 Extracting YouTube transcript..."):
                    try:
                        transcript = extract_transcript(youtube_url)
                        if transcript:
                            # Get video title
                            import yt_dlp
                            ydl_opts = {'quiet': True, 'no_warnings': True}
                            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                                info = ydl.extract_info(youtube_url, download=False)
                                video_title = info.get('title', 'Unknown Video')
                            st.session_state.video_title = video_title
                            st.session_state.processed_url = youtube_url
                            st.session_state.transcript = transcript
                            st.success(f"✓ Found YouTube transcript ({len(transcript)} characters)")
                        else:
                            st.error("❌ No transcript available. This video doesn't have captions (manual or auto-generated). Please try a different video or paste the transcript manually.")
                            return
                    except Exception as e:
                        st.error(f"❌ Failed to extract transcript: {str(e)}. Please try a different video or paste the transcript manually.")
                        return
            else:  # Paste Transcript
                # Use pasted transcript
                transcript = pasted_transcript.strip()
                st.session_state.transcript = transcript
                st.session_state.video_title = "Pasted Transcript"
                st.session_state.processed_url = None  # No URL for pasted transcripts
                st.success(f"✓ Using pasted transcript ({len(transcript)} characters)")
            
            # Step 3: Generate summary (always in English)
            with st.spinner("🤖 Generating AI summary..."):
                summary = generate_summary(
                    transcript,
                    output_types,
                    additional_instructions,
                    api_key,
                    "English"  # Always use English
                )
                st.session_state.summary_result = summary
                st.session_state.last_output_types = output_types
                st.success("✓ Summary generated successfully!")
            
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
            st.session_state.summary_result = None
    
    # Results section
    if st.session_state.summary_result:
        st.markdown('<p class="section-header">📄 Results</p>', unsafe_allow_html=True)
        
        # Display video title
        if st.session_state.video_title:
            st.info(f"**Video:** {st.session_state.video_title}")
        
        # Display summary (markdown already contains section headers)
        # Use unsafe_allow_html to render details/summary tags for quiz questions
        st.markdown(st.session_state.summary_result, unsafe_allow_html=True)
        
        # PDF download button
        st.markdown("---")
        try:
            pdf_buffer = generate_pdf(
                st.session_state.summary_result,
                st.session_state.video_title or "YouTube Video Summary"
            )
            
            st.download_button(
                label="📥 Download as PDF",
                data=pdf_buffer.getvalue(),
                file_name=f"{st.session_state.video_title or 'summary'}.pdf".replace('/', '_'),
                mime="application/pdf",
                type="primary",
                use_container_width=True
            )
        except Exception as e:
            st.error(f"Failed to generate PDF: {str(e)}")
        
        # Optional: Show full transcript in expander
        if st.session_state.transcript:
            with st.expander("📝 Show full transcript"):
                st.text_area(
                    "Full Transcript",
                    value=st.session_state.transcript,
                    height=300,
                    label_visibility="collapsed"
                )


if __name__ == "__main__":
    main()
