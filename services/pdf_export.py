"""
PDF export utilities.
Converts markdown summaries to PDF format using reportlab.
"""

import re
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_CENTER


def parse_markdown_to_elements(markdown_text: str, styles, collect_quiz_answers=False):
    """
    Parse markdown text and convert to reportlab elements.
    Handles HTML details/summary tags for quiz questions.
    
    Args:
        markdown_text: Markdown formatted text
        styles: ReportLab style sheet
        collect_quiz_answers: If True, returns (elements, quiz_answers_list) for separate answer section
        
    Returns:
        List of reportlab elements (Paragraphs, Spacers, etc.) or tuple if collect_quiz_answers=True
    """
    elements = []
    quiz_answers = []  # Store (question_num, question, answer) tuples
    
    # First, extract and process HTML details/summary tags for quiz questions
    # Pattern to match <details><summary>Q: ...</summary>A: ...</details>
    details_pattern = r'<details>\s*<summary>(.*?)</summary>\s*(.*?)</details>'
    
    def replace_details(match):
        question = match.group(1).strip()
        answer = match.group(2).strip()
        # Remove Q: and A: prefixes if present
        question = re.sub(r'^Q:\s*', '', question, flags=re.IGNORECASE)
        answer = re.sub(r'^A:\s*', '', answer, flags=re.IGNORECASE)
        # Return a special marker format that we'll process
        return f"__QUIZ_QUESTION__{question}__QUIZ_ANSWER__{answer}__QUIZ_END__"
    
    # Replace all details tags with our marker format
    processed_text = re.sub(details_pattern, replace_details, markdown_text, flags=re.DOTALL | re.IGNORECASE)
    
    # Now process line by line
    lines = processed_text.split('\n')
    question_num = 1
    
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        
        if not line:
            elements.append(Spacer(1, 0.2 * inch))
            i += 1
            continue
        
        # Check for quiz question format (our special marker)
        if '__QUIZ_QUESTION__' in line:
            # Extract question and answer
            match = re.search(r'__QUIZ_QUESTION__(.*?)__QUIZ_ANSWER__(.*?)__QUIZ_END__', line, re.DOTALL)
            if match:
                question = match.group(1).strip()
                answer = match.group(2).strip()
                
                # Clean formatting
                question_clean = re.sub(r'\*\*(.*?)\*\*', r'\1', question)
                answer_clean = re.sub(r'\*\*(.*?)\*\*', r'\1', answer)
                
                # Store answer for answer key section
                quiz_answers.append((question_num, question_clean, answer_clean))
                
                # Create question style (bold, slightly larger)
                question_style = ParagraphStyle(
                    'QuestionStyle',
                    parent=styles['Normal'],
                    fontSize=11,
                    fontName='Helvetica-Bold',
                    textColor='#2c3e50',
                    spaceAfter=6
                )
                
                # Add question only (answers go in separate section)
                question_text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', question)
                elements.append(Paragraph(f"Q{question_num}: {question_text}", question_style))
                elements.append(Spacer(1, 0.15 * inch))
                
                question_num += 1
                i += 1
                continue
        
        # Check for headers (## Header or # Header)
        if line.startswith('##'):
            # H2 header
            header_text = line[2:].strip()
            elements.append(Spacer(1, 0.3 * inch))
            elements.append(Paragraph(header_text, styles['Heading2']))
            elements.append(Spacer(1, 0.2 * inch))
        elif line.startswith('#'):
            # H1 header
            header_text = line[1:].strip()
            elements.append(Spacer(1, 0.3 * inch))
            elements.append(Paragraph(header_text, styles['Heading1']))
            elements.append(Spacer(1, 0.2 * inch))
        elif line.startswith('- ') or line.startswith('* '):
            # Bullet point
            bullet_text = line[2:].strip()
            # Clean up markdown formatting
            bullet_text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', bullet_text)
            bullet_text = re.sub(r'_(.*?)_', r'<i>\1</i>', bullet_text)
            elements.append(Paragraph(f"• {bullet_text}", styles['Normal']))
            elements.append(Spacer(1, 0.1 * inch))
        elif re.match(r'^\d+\.', line):
            # Numbered list
            numbered_text = re.sub(r'^\d+\.\s*', '', line)
            numbered_text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', numbered_text)
            numbered_text = re.sub(r'_(.*?)_', r'<i>\1</i>', numbered_text)
            elements.append(Paragraph(numbered_text, styles['Normal']))
            elements.append(Spacer(1, 0.1 * inch))
        else:
            # Regular paragraph - check if it contains HTML tags we need to remove
            para_text = line
            # Remove any remaining HTML tags (like <details>, <summary>, etc.)
            para_text = re.sub(r'<[^>]+>', '', para_text)
            # Clean up markdown formatting
            para_text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', para_text)
            para_text = re.sub(r'_(.*?)_', r'<i>\1</i>', para_text)
            para_text = re.sub(r'`(.*?)`', r'<font face="Courier">\1</font>', para_text)
            
            # Escape HTML special characters that reportlab doesn't handle
            para_text = para_text.replace('&', '&amp;')
            para_text = para_text.replace('<', '&lt;').replace('>', '&gt;')
            # But restore our formatting tags
            para_text = para_text.replace('&lt;b&gt;', '<b>').replace('&lt;/b&gt;', '</b>')
            para_text = para_text.replace('&lt;i&gt;', '<i>').replace('&lt;/i&gt;', '</i>')
            para_text = para_text.replace('&lt;font face="Courier"&gt;', '<font face="Courier">')
            para_text = para_text.replace('&lt;/font&gt;', '</font>')
            
            elements.append(Paragraph(para_text, styles['Normal']))
            elements.append(Spacer(1, 0.15 * inch))
        
        i += 1
    
    if collect_quiz_answers:
        return elements, quiz_answers
    return elements


def create_answer_key_section(quiz_answers, styles):
    """
    Create PDF elements for the answer key section.
    
    Args:
        quiz_answers: List of (question_num, question, answer) tuples
        styles: ReportLab style sheet
        
    Returns:
        List of reportlab elements for the answer key
    """
    elements = []
    
    if not quiz_answers:
        return elements
    
    # Add page break before answer key
    elements.append(PageBreak())
    elements.append(Spacer(1, 0.3 * inch))
    
    # Answer key header
    answer_key_header = ParagraphStyle(
        'AnswerKeyHeader',
        parent=styles['Heading1'],
        fontSize=16,
        textColor='#2c3e50',
        spaceAfter=20,
        alignment=TA_CENTER
    )
    elements.append(Paragraph("Answer Key", answer_key_header))
    elements.append(Spacer(1, 0.3 * inch))
    
    # Create styles for answers
    answer_question_style = ParagraphStyle(
        'AnswerQuestionStyle',
        parent=styles['Normal'],
        fontSize=11,
        fontName='Helvetica-Bold',
        textColor='#2c3e50',
        spaceAfter=6
    )
    
    answer_text_style = ParagraphStyle(
        'AnswerTextStyle',
        parent=styles['Normal'],
        fontSize=10,
        textColor='#5a6c7d',
        leftIndent=20,
        spaceAfter=12
    )
    
    # Add each answer
    for q_num, question, answer in quiz_answers:
        # Clean formatting for answer
        answer_formatted = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', answer)
        question_formatted = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', question)
        
        elements.append(Paragraph(f"Q{q_num}: {question_formatted}", answer_question_style))
        elements.append(Spacer(1, 0.1 * inch))
        elements.append(Paragraph(f"A: {answer_formatted}", answer_text_style))
        elements.append(Spacer(1, 0.2 * inch))
    
    return elements


def generate_pdf(summary_markdown: str, video_title: str) -> BytesIO:
    """
    Generate a PDF from markdown summary text.
    
    Args:
        summary_markdown: Markdown formatted summary text
        video_title: Title of the YouTube video
        
    Returns:
        BytesIO buffer containing the PDF data
    """
    # Create a BytesIO buffer to hold the PDF
    buffer = BytesIO()
    
    # Create the PDF document
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=72
    )
    
    # Get styles
    styles = getSampleStyleSheet()
    
    # Create custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=20,
        textColor='#2c3e50',
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    # Build the PDF content
    story = []
    
    # Add title
    story.append(Paragraph(video_title, title_style))
    story.append(Spacer(1, 0.5 * inch))
    
    # Add a horizontal line (using a paragraph with border)
    story.append(Spacer(1, 0.2 * inch))
    
    # Parse and add markdown content (collect quiz answers separately)
    elements, quiz_answers = parse_markdown_to_elements(summary_markdown, styles, collect_quiz_answers=True)
    story.extend(elements)
    
    # Add answer key section if there are quiz questions
    if quiz_answers:
        answer_key_elements = create_answer_key_section(quiz_answers, styles)
        story.extend(answer_key_elements)
    
    # Build the PDF
    doc.build(story)
    
    # Reset buffer position to beginning
    buffer.seek(0)
    
    return buffer

