
import pypdf
import sys

filename = r"c:\Sam\College indoor Navigation\src\data\All data  (1).pdf"

try:
    reader = pypdf.PdfReader(filename)
    print(f"Number of pages: {len(reader.pages)}")
    text_content = ""
    for page in reader.pages:
        text = page.extract_text()
        if text:
            text_content += text + "\n--PAGE BREAK--\n"
    
    if len(text_content.strip()) < 10:
        print("Text extraction resulted in empty or very little text. This might be a scanned PDF.")
    else:
        print(text_content)

except Exception as e:
    print(f"Error: {e}")
