import pypdf
import sys
import os

pdf_path = os.path.join("src", "data", "All data  (1).pdf")

def extract_text(pdf_path):
    try:
        if not os.path.exists(pdf_path):
            return f"File not found: {pdf_path}"
        reader = pypdf.PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n--PAGE BREAK--\n"
        return text
    except Exception as e:
        return f"Error: {str(e)}"

if __name__ == "__main__":
    print(extract_text(pdf_path))
