"""
Prompt templates and helpers for generating YouTube video summaries.
Builds dynamic prompts based on user-selected output types and instructions.
"""


def build_summary_prompt(
    transcript: str,
    output_types: list[str],
    additional_instructions: str = "",
    output_language: str = "English"
) -> tuple[str, str]:
    """
    Build the system and user prompts for OpenAI chat completion.
    
    Args:
        transcript: The full transcript text
        output_types: List of selected output types (e.g., ["Short Summary", "Key Ideas"])
        additional_instructions: Optional user-provided instructions
        output_language: Language for the output summary (default: English)
        
    Returns:
        Tuple of (system_prompt, user_prompt)
    """
    # System prompt - defines the assistant's role
    system_prompt = (
        f"You are an assistant that summarizes YouTube videos for study and note-taking. "
        f"You respond ONLY in {output_language}. Your responses are clear, well-structured, and "
        f"designed to help students and professionals understand and retain key information. "
        f"CRITICAL: Generate ONLY the sections that are explicitly requested in the user prompt. "
        f"Do NOT add any sections that were not requested. For quotes, use LITERAL, EXACT wording "
        f"from the transcript - do not modify, paraphrase, or censor any words, including profanity."
    )
    
    # Map output types to section descriptions
    section_descriptions = {
        "Short Summary": "a concise 1-2 paragraph summary of the entire video",
        "Detailed Summary": "a comprehensive, detailed summary covering all major points, concepts, and discussions in the video. This should be more extensive than the short summary, providing thorough coverage of the content.",
        "Quiz Questions": "quiz questions with answers in a collapsible format. Format each question as: <details><summary>Q: [question text]</summary>A: [answer text]</details>",
        "Key Statistics": "important numbers, data points, percentages, or statistics mentioned in the video"
    }
    
    # Build the output requirements section
    output_requirements = []
    for output_type in output_types:
        if output_type in section_descriptions:
            output_requirements.append(f"- {output_type}: {section_descriptions[output_type]}")
    
    # Build the user prompt
    user_prompt_parts = [
        "Please analyze the following YouTube video transcript and create a summary with ONLY the sections requested below.",
        "",
        "**CRITICAL: Generate ONLY the requested sections. Do NOT add any sections that were not requested.**",
        "",
        "**Required Output Sections (generate ONLY these):**",
    ]
    user_prompt_parts.extend(output_requirements)
    
    # Always include instruction to ignore sponsored segments
    user_prompt_parts.extend([
        "",
        "**Important Guidelines:**",
        "- Ignore and exclude any sponsored segments, advertisements, or promotional content from the summary",
        "- Focus only on the actual educational or informational content of the video"
    ])
    
    if additional_instructions.strip():
        user_prompt_parts.extend([
            "",
            "**Additional Instructions:**",
            additional_instructions.strip()
        ])
    
    user_prompt_parts.extend([
        "",
        "**Format Requirements:**",
        f"- Write everything in {output_language}",
        "- Use clear markdown formatting with ## for section headers",
        "- Use bullet points (-) for lists",
        "- Use numbered lists (1.) for sequential items",
        "- For Quiz Questions: Use HTML <details> and <summary> tags to hide answers. Format: <details><summary>Q: [question]</summary>A: [answer]</details>",
        "- Generate ONLY the sections listed above. Do NOT add any other sections.",
        "",
        "**Transcript:**",
        transcript
    ])
    
    user_prompt = "\n".join(user_prompt_parts)
    
    return system_prompt, user_prompt

