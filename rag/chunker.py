import re

def chunk_text(text):
    """Optimized chunking for structured ERP procedures."""
    
    # Split by major sections (--- separator)
    sections = re.split(r'\n---\n', text)
    
    chunks = []
    
    for section in sections:
        section = section.strip()
        if not section:
            continue
            
        # Split by FICHE RAG procedures
        procedures = re.split(r'(?=### FICHE RAG-\d+:)', section)
        
        for procedure in procedures:
            procedure = procedure.strip()
            if len(procedure) < 100:  # Too short
                continue
                
            # If procedure is too long, split by logical sections
            if len(procedure) > 800:
                # Try to split by major sections (Solution, Module, etc.)
                major_sections = re.split(r'(?=\*\*(Solution|Module|Prérequis|Impact|Workflow|Étape):)', procedure)
                
                current_chunk = []
                current_length = 0
                
                for major_section in major_sections:
                    major_section = major_section.strip()
                    if not major_section:
                        continue
                    
                    if current_length + len(major_section) <= 600:
                        current_chunk.append(major_section)
                        current_length += len(major_section)
                    else:
                        if current_chunk:
                            chunks.append('\n'.join(current_chunk))
                        current_chunk = [major_section]
                        current_length = len(major_section)
                
                if current_chunk:
                    chunks.append('\n'.join(current_chunk))
            else:
                chunks.append(procedure)
    
    # If still only 1 chunk, split by size
    if len(chunks) <= 1:
        chunks = []
        # Split by character count for better distribution
        chunk_size = 800
        for i in range(0, len(text), chunk_size):
            chunk = text[i:i + chunk_size]
            if chunk.strip():
                chunks.append(chunk.strip())
    
    print(f"✓ Created {len(chunks)} optimized chunks")
    return chunks

def trim_context(context, max_chars=1000):
    """Simple trim - keep only first max_chars."""
    if len(context) <= max_chars:
        return context
    
    # Keep complete procedures
    chunks = context.split('\n---\n')
    trimmed = ""
    current_length = 0
    
    for chunk in chunks:
        if current_length + len(chunk) + 5 <= max_chars:
            if trimmed:
                trimmed += "\n---\n"
            trimmed += chunk
            current_length += len(chunk) + 5
        else:
            break
    
    return trimmed
