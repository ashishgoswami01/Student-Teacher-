import re
from typing import List, Dict

def split_into_chapters(text: str) -> List[Dict]:
    """
    Splits raw text into chapters based on common headings.
    Returns a list of dictionaries containing chapter title and content.
    """
    # Regex to match "Chapter X" or "Unit X" at the beginning of a line or surrounded by newlines
    # Matches formats like "Chapter 1", "CHAPTER 2: Power Play", "Unit III"
    pattern = r'(?i)^\s*(chapter|unit)\s+[0-9a-z]+\b.*?(?=\n)'
    
    matches = list(re.finditer(pattern, text, re.MULTILINE))
    
    if not matches:
        # If no explicit chapters found, treat the whole text as one document
        return [{"id": 1, "title": "Complete Document", "content": text}]
    
    chapters = []
    for i, match in enumerate(matches):
        start_idx = match.start()
        end_idx = matches[i+1].start() if i + 1 < len(matches) else len(text)
        
        # Extract title (first line of the match)
        title_line = match.group().strip()
        # Clean title
        title = title_line[:50] + "..." if len(title_line) > 50 else title_line
        
        content = text[start_idx:end_idx].strip()
        
        chapters.append({
            "id": i + 1,
            "title": title.title(),
            "content": content
        })
        
    return chapters
