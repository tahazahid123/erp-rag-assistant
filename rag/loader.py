from PyPDF2 import PdfReader
import os

def load_pdf(path: str) -> str:
    """Load PDF or text file."""
    # Check if it's a text file
    if path.endswith('.txt'):
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()
    
    # Otherwise treat as PDF
    reader = PdfReader(path)
    return "\n".join(page.extract_text() or "" for page in reader.pages)
