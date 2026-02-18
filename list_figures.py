import fitz
import re

pdf_path = r"c:\Users\power\Desktop\irfoç\699689223-Al-brooks-trading-price-action-bar-by-bar.pdf"
doc = fitz.open(pdf_path)

# Search every page for "FIGURE" captions
print("=== ALL FIGURE CAPTIONS FOUND IN PDF ===\n")
figure_map = {}

for page_num in range(doc.page_count):
    page = doc[page_num]
    text = page.get_text()
    lines = text.split('\n')
    for line in lines:
        line = line.strip()
        # Match "FIGURE X.Y" or "Figure X.Y" patterns
        match = re.match(r'(FIGURE|Figure)\s+(\d+\.\d+[a-z]?)\s*(.*)', line)
        if match:
            fig_num = match.group(2)
            caption = match.group(3).strip()
            if fig_num not in figure_map:
                figure_map[fig_num] = {
                    'page': page_num + 1,
                    'caption': caption[:200]
                }

# Print sorted
for fig_num in sorted(figure_map.keys(), key=lambda x: [int(p) for p in re.findall(r'\d+', x)]):
    info = figure_map[fig_num]
    print(f"Figure {fig_num} (Page {info['page']}): {info['caption']}")

doc.close()
print(f"\nTotal unique figures found: {len(figure_map)}")
