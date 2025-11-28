"""
OpenAI chat model summarization service.
Generates custom summaries from transcripts using GPT models with chunking support.
"""

import os
from openai import OpenAI
from typing import Optional
from prompts.summary_prompts import build_summary_prompt


def chunk_transcript(transcript: str, max_chars: int = 15000) -> list[str]:
    """
    Split a long transcript into smaller chunks for processing.
    
    Args:
        transcript: The full transcript text
        max_chars: Maximum characters per chunk
        
    Returns:
        List of transcript chunks
    """
    if len(transcript) <= max_chars:
        return [transcript]
    
    chunks = []
    current_chunk = ""
    
    # Split by sentences (rough approximation using periods and newlines)
    sentences = transcript.replace('\n', ' ').split('. ')
    
    for sentence in sentences:
        # If adding this sentence would exceed the limit, save current chunk
        if len(current_chunk) + len(sentence) + 2 > max_chars and current_chunk:
            chunks.append(current_chunk.strip())
            current_chunk = sentence
        else:
            if current_chunk:
                current_chunk += ". " + sentence
            else:
                current_chunk = sentence
    
    # Add the last chunk
    if current_chunk:
        chunks.append(current_chunk.strip())
    
    return chunks


def summarize_chunk(
    chunk: str,
    output_types: list[str],
    additional_instructions: str,
    api_key: Optional[str] = None,
    output_language: str = "English"
) -> str:
    """
    Summarize a single chunk of transcript.
    
    Args:
        chunk: Transcript chunk text
        output_types: List of selected output types
        additional_instructions: User-provided instructions
        api_key: OpenAI API key (optional)
        output_language: Language for the output summary
        
    Returns:
        Summary text for this chunk
    """
    system_prompt = (
        f"You are an assistant that summarizes YouTube video transcripts. "
        f"Respond ONLY in {output_language}. Create a concise summary focusing on key points. "
        f"Generate ONLY what is requested - do not add extra sections."
    )
    
    user_prompt = (
        f"Summarize the following transcript segment, focusing on the main ideas:\n\n{chunk}"
    )
    
    client = OpenAI(api_key=api_key) if api_key else OpenAI()
    
    try:
        # Each request is independent - no chat history
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7
        )
        return response.choices[0].message.content
    except Exception as e:
        raise Exception(f"Failed to summarize chunk: {str(e)}")


def generate_summary(
    transcript: str,
    output_types: list[str],
    additional_instructions: str = "",
    api_key: Optional[str] = None,
    output_language: str = "English"
) -> str:
    """
    Generate a custom summary from a transcript using OpenAI chat model.
    Handles long transcripts by chunking and two-stage summarization.
    
    Args:
        transcript: The full transcript text
        output_types: List of selected output types (e.g., ["Short Summary", "Key Ideas"])
        additional_instructions: Optional user-provided instructions
        api_key: OpenAI API key (optional, uses env var if not provided)
        output_language: Language for the output summary (default: English)
        
    Returns:
        Formatted markdown summary
        
    Raises:
        Exception: If summarization fails
    """
    if not output_types:
        raise Exception("At least one output type must be selected.")
    
    client = OpenAI(api_key=api_key) if api_key else OpenAI()
    
    # Check if transcript needs chunking (roughly 10k characters = ~2000 tokens)
    chunks = chunk_transcript(transcript, max_chars=10000)
    
    # If transcript is long, use two-stage summarization
    if len(chunks) > 1:
        # Stage 1: Summarize each chunk
        chunk_summaries = []
        for i, chunk in enumerate(chunks):
            try:
                chunk_summary = summarize_chunk(chunk, output_types, additional_instructions, api_key, output_language)
                chunk_summaries.append(chunk_summary)
            except Exception as e:
                # If chunk summarization fails, include original chunk
                chunk_summaries.append(f"[Chunk {i+1} summary unavailable: {str(e)}]")
        
        # Stage 2: Combine chunk summaries into final summary
        combined_transcript = "\n\n---\n\n".join(chunk_summaries)
        system_prompt, user_prompt = build_summary_prompt(
            combined_transcript,
            output_types,
            additional_instructions,
            output_language
        )
    else:
        # Single-stage: summarize directly
        system_prompt, user_prompt = build_summary_prompt(
            transcript,
            output_types,
            additional_instructions,
            output_language
        )
    
    try:
        # Each request is independent - fresh context, no chat history
        # This ensures no previous conversation affects the current request
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        error_msg = str(e)
        if 'api_key' in error_msg.lower() or 'authentication' in error_msg.lower():
            raise Exception("OpenAI API key is missing or invalid. Please check your .env file.")
        elif 'rate limit' in error_msg.lower():
            raise Exception("OpenAI API rate limit exceeded. Please wait a moment and try again.")
        elif 'context_length' in error_msg.lower() or 'token' in error_msg.lower():
            raise Exception("Transcript is too long. Please try a shorter video.")
        else:
            raise Exception(f"Summarization failed: {error_msg}")

