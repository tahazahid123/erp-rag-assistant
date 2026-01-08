import PyPDF2

def extract_pdf_text(pdf_path, output_path):
    """Extract all text from PDF and write to output file."""
    with open(pdf_path, 'rb') as file:
        reader = PyPDF2.PdfReader(file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
    
    with open(output_path, 'w', encoding='utf-8') as file:
        file.write(text)

if __name__ == "__main__":
    extract_pdf_text("Guide utilisation TMS (1).pdf", "raw_guide.txt")
