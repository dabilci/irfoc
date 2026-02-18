import fitz
import re
import os

pdf_path = r"c:\Users\power\Desktop\irfoç\699689223-Al-brooks-trading-price-action-bar-by-bar.pdf"
doc = fitz.open(pdf_path)

output_dir = r"c:\Users\power\Desktop\irfoç\key_figures"
os.makedirs(output_dir, exist_ok=True)

# Let me check the raw text of pages with images to see formatting
# Check pages 11-20 (which we know have chart images)
print("=== RAW TEXT SAMPLES FROM CHART PAGES ===\n")
for page_num in [10, 11, 12, 13, 14]:
    page = doc[page_num]
    text = page.get_text()
    print(f"--- Page {page_num + 1} ---")
    # Show first 500 chars
    print(text[:800])
    print("...")
    print()

doc.close()
