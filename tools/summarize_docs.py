import os
import subprocess

SUMMARY_SCHEMA = """
MODULE:
PURPOSE:
MAIN ACTIONS:
MANDATORY DATA:
BUSINESS RULES:
COMMON ERRORS:
FREQUENT QUESTIONS:
"""

def summarize_with_ollama(content, section_name):
    """Generate summary using Ollama mistral."""
    prompt = f"""
Summarize this ERP guide section using EXACTLY this format:

{SUMMARY_SCHEMA}

Content to summarize:
{content}

Section: {section_name}

Respond ONLY with the exact format above. Do not use French labels. Do not add or remove sections.
"""
    
    try:
        result = subprocess.run(
            ["ollama", "run", "mistral"],
            input=prompt,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            timeout=60
        )
        
        return result.stdout.strip()
    except Exception as e:
        print(f"Error summarizing {section_name}: {e}")
        return f"# Erreur de résumé pour {section_name}"

def process_docs():
    """Process all docs and generate summaries."""
    docs_dir = "docs"
    summaries_dir = "summaries"
    
    os.makedirs(summaries_dir, exist_ok=True)
    
    for filename in os.listdir(docs_dir):
        if filename.endswith('.txt'):
            section_name = filename.replace('.txt', '')
            filepath = os.path.join(docs_dir, filename)
            
            with open(filepath, 'r', encoding='utf-8') as file:
                content = file.read()
            
            print(f"Summarizing {section_name}...")
            summary = summarize_with_ollama(content, section_name)
            
            summary_path = os.path.join(summaries_dir, f"{section_name}_summary.txt")
            with open(summary_path, 'w', encoding='utf-8') as file:
                file.write(summary)

if __name__ == "__main__":
    process_docs()
