
import pypdf

filename = r"c:\Sam\College indoor Navigation\src\data\02 (2).pdf"

try:
    reader = pypdf.PdfReader(filename)
    text_content = ""
    for page in reader.pages:
        text_content += page.extract_text() + "\n"
    
    if len(text_content.strip()) < 50:
        print("PDF extracted text is too short. Likely scanned.")
    else:
        print("PDF Content Extracted Successfully:")
        print(text_content)

except Exception as e:
    print(f"Error reading PDF: {e}")
