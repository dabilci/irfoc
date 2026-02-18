import fitz
import re
import os
import json

pdf_path = r"c:\Users\power\Desktop\irfoç\699689223-Al-brooks-trading-price-action-bar-by-bar.pdf"
doc = fitz.open(pdf_path)

output_dir = r"c:\Users\power\Desktop\irfoç\key_figures"
os.makedirs(output_dir, exist_ok=True)

# Parse the TOC from pages 3-10 (which had all the figure listings)
all_figures = {}
for page_num in range(2, 11):
    page = doc[page_num]
    text = page.get_text()
    lines = text.split('\n')
    
    for line in lines:
        line = line.strip()
        # Match pattern: "Figure X.Y Caption...PageNum"
        match = re.match(r'Figure\s+(\d+\.\d+[a-z]?)\s+(.*?)(?:…+|\.{3,})(\d+)', line)
        if match:
            fig_num = match.group(1)
            caption = match.group(2).strip()
            ref_page = int(match.group(3))
            all_figures[fig_num] = {'caption': caption, 'ref_page': ref_page}

# We know the PDF content starts around page 11 (0-indexed: page 10)
# The ref_page numbers likely represent the actual book page numbers
# Let's find the offset: page 11 of PDF shows "10" as page number
# So offset = PDF_page - book_page = 11 - 10 = 1
# Actual PDF page = ref_page + 1 (approximately)

# Actually let me check: the TOC says figures start at various pages
# Let's check what the first chart appears on
# We know page11_img0.png (PDF page 11, 0-indexed) is the first chart
# And from TOC, Figure 1.1 is on ref_page around... let me check

# Sort figures by ref_page to see the mapping
sorted_figs = sorted(all_figures.items(), key=lambda x: x[1]['ref_page'])

# Print first 10 to understand mapping
print("First 10 figures:")
for fig_num, info in sorted_figs[:10]:
    print(f"  Figure {fig_num}: ref_page={info['ref_page']}, caption={info['caption'][:80]}")

# The images we extracted earlier: page11_img0.png = Figure 1.1 (likely)
# Let me figure out: if Figure 1.1 ref_page is X, and it's on PDF page 11 (1-indexed)
# then offset = 11 - X

fig_1_1 = all_figures.get('1.1', {})
print(f"\nFigure 1.1 ref_page: {fig_1_1.get('ref_page')}")
# If ref_page = 10, then PDF page = ref_page + 1 = 11

# Let's check by looking for the page number pattern on each page
# Actually: since each page has a page number at the top, let me use that
first_chart_page = None
for page_num in range(10, 20):
    page = doc[page_num]
    text = page.get_text().strip()
    first_num = text.split('\n')[0].strip()
    imgs = page.get_images(full=True)
    big_imgs = sum(1 for img in imgs if doc.extract_image(img[0]).get('width', 0) > 400)
    print(f"  PDF page {page_num+1}: page_number='{first_num}', big_images={big_imgs}")

# Now let's figure out the offset
# Each content page starts with the page number
# PDF page 11 (0-indexed: 10) has "10" as first line -> book page 10
# So: pdf_page(0-indexed) = book_page + 0
# Or: pdf_page(1-indexed) = book_page + 1

# Let's compute: actual PDF page (0-indexed) = ref_page
# So to get our image files: page{ref_page + 1}_img0.png

# Now identify the most relevant figures for our BTC pattern
print("\n\n=== SCORING FIGURES FOR BTC PATTERN MATCH ===\n")

scored_figs = []
for fig_num, info in all_figures.items():
    cap = info['caption'].lower()
    score = 0
    tags = []
    
    # Spike & Channel patterns
    if 'spike' in cap and 'channel' in cap:
        score += 15; tags.append('SPIKE+CHANNEL')
    elif 'spike' in cap:
        score += 5; tags.append('spike')
    elif 'channel' in cap:
        score += 4; tags.append('channel')
    
    # EMA pullback
    if 'ema' in cap and 'pullback' in cap:
        score += 12; tags.append('EMA PULLBACK')
    elif 'ema' in cap:
        score += 3; tags.append('ema')
    elif 'pullback' in cap:
        score += 4; tags.append('pullback')
    
    # Bear-specific
    if 'bear' in cap and 'trend' in cap:
        score += 8; tags.append('BEAR TREND')
    elif 'bear' in cap:
        score += 3; tags.append('bear')
    if 'bear' in cap and 'flag' in cap:
        score += 8; tags.append('BEAR FLAG')
    
    # Failed breakout
    if 'failed' in cap and 'breakout' in cap:
        score += 10; tags.append('FAILED BREAKOUT')
    elif 'failed' in cap:
        score += 3; tags.append('failed')
    elif 'breakout' in cap:
        score += 2; tags.append('breakout')
    
    # Two-legged pullback
    if 'two' in cap and 'leg' in cap:
        score += 10; tags.append('TWO-LEGGED')
    
    # L2 / Low 2
    if 'low 2' in cap or ' l2' in cap:
        score += 8; tags.append('LOW 2/L2')
    if 'high 2' in cap or ' h2' in cap:
        score += 5; tags.append('HIGH 2/H2')
    
    # Wedge
    if 'wedge' in cap:
        score += 5; tags.append('wedge')
    
    # Double top
    if 'double top' in cap:
        score += 4; tags.append('double top')
    
    # Reversal
    if 'reversal' in cap:
        score += 3; tags.append('reversal')
    
    # Signal bar
    if 'signal' in cap:
        score += 3; tags.append('signal')
    
    if score > 0:
        scored_figs.append({
            'fig_num': fig_num,
            'score': score,
            'tags': tags,
            'ref_page': info['ref_page'],
            'caption': info['caption']
        })

scored_figs.sort(key=lambda x: x['score'], reverse=True)

print("TOP 20 MATCHING FIGURES:\n")
for item in scored_figs[:20]:
    pdf_page = item['ref_page'] + 1  # 1-indexed PDF page
    print(f"  Score {item['score']:2d} | Figure {item['fig_num']} (PDF page ~{pdf_page})")
    print(f"           Caption: {item['caption'][:130]}")
    print(f"           Tags: {', '.join(item['tags'])}")
    print()

# Extract the TOP matching figure images
print("\n=== EXTRACTING TOP FIGURE IMAGES ===\n")
for item in scored_figs[:12]:
    pdf_page_0idx = item['ref_page']  # 0-indexed
    if pdf_page_0idx < 0 or pdf_page_0idx >= doc.page_count:
        continue
    
    page = doc[pdf_page_0idx]
    images = page.get_images(full=True)
    
    for img_idx, img in enumerate(images):
        xref = img[0]
        try:
            base_image = doc.extract_image(xref)
            if base_image:
                w = base_image.get("width", 0)
                h = base_image.get("height", 0)
                if w > 400 and h > 200:
                    image_bytes = base_image["image"]
                    image_ext = base_image["ext"]
                    fname = f"fig{item['fig_num']}_score{item['score']}.{image_ext}"
                    fpath = os.path.join(output_dir, fname)
                    with open(fpath, "wb") as f:
                        f.write(image_bytes)
                    print(f"  Saved: {fname} ({w}x{h}) - {item['caption'][:80]}")
        except:
            pass

doc.close()
print("\nDone!")
