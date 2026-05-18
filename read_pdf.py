import sys
import pypdf

def extract_text(pdf_path, max_pages=5):
    try:
        reader = pypdf.PdfReader(pdf_path)
        num_pages = len(reader.pages)
        print(f"--- {pdf_path} ({num_pages} pages) ---")
        for i in range(min(num_pages, max_pages)):
            page = reader.pages[i]
            text = page.extract_text()
            print(f"[Page {i+1}]")
            print(text.strip()[:1000]) # Print first 1000 characters per page
            print("-" * 40)
    except Exception as e:
        print(f"Error reading {pdf_path}: {e}")

extract_text("Chapter2_PowerPlay_StudentCopy.pdf", max_pages=3)
print("\n=========================================\n")
extract_text("hegp102.pdf", max_pages=3)
