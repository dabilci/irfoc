import subprocess
import sys

# Install required packages
subprocess.check_call([sys.executable, "-m", "pip", "install", "PyMuPDF", "--quiet"])

import fitz  # PyMuPDF
import os

pdf_path = r"c:\Users\power\Desktop\irfoç\699689223-Al-brooks-trading-price-action-bar-by-bar.pdf"
output_dir = r"c:\Users\power\Desktop\irfoç\figures"
os.makedirs(output_dir, exist_ok=True)

doc = fitz.open(pdf_path)

print(f"Total pages: {doc.page_count}")

# First, let's look at the table of contents to understand the structure
toc = doc.get_toc()
if toc:
    print("\n=== TABLE OF CONTENTS ===")
    for item in toc[:50]:
        print(f"  Level {item[0]}: {item[1]} (page {item[2]})")

# Let's search for figure references in the text
print("\n=== SEARCHING FOR FIGURE REFERENCES ===")
figure_pages = []
for page_num in range(min(doc.page_count, 50)):  # First 50 pages for structure
    page = doc[page_num]
    text = page.get_text()
    if "FIGURE" in text.upper() or "Figure" in text:
        lines = text.split('\n')
        for line in lines:
            if 'Figure' in line or 'FIGURE' in line:
                clean = line.strip()[:120]
                if clean:
                    print(f"  Page {page_num + 1}: {clean}")
                    if page_num not in figure_pages:
                        figure_pages.append(page_num)

# Extract images from pages that have figures - first 30 figure pages
print(f"\n=== EXTRACTING IMAGES FROM FIGURE PAGES ===")
extracted = 0
for page_num in range(doc.page_count):
    page = doc[page_num]
    images = page.get_images(full=True)
    if images:
        for img_idx, img in enumerate(images):
            if extracted >= 100:
                break
            xref = img[0]
            try:
                base_image = doc.extract_image(xref)
                if base_image:
                    image_bytes = base_image["image"]
                    image_ext = base_image["ext"]
                    w = base_image.get("width", 0)
                    h = base_image.get("height", 0)
                    # Only save meaningful images (charts, not tiny icons)
                    if w > 200 and h > 150:
                        fname = f"page{page_num+1}_img{img_idx}.{image_ext}"
                        fpath = os.path.join(output_dir, fname)
                        with open(fpath, "wb") as f:
                            f.write(image_bytes)
                        print(f"  Extracted: {fname} ({w}x{h})")
                        extracted += 1
            except Exception as e:
                pass
    if extracted >= 100:
        break

print(f"\nTotal images extracted: {extracted}")
doc.close()
