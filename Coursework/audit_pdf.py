import fitz # pymupdf

pdf_path = r"d:\Carsharing\Mobile\Пояснительная_записка_Каршеринг.pdf"
doc = fitz.open(pdf_path)

print(f"=== Total pages: {len(doc)} ===")

for page_num in range(len(doc)):
    page = doc[page_num]
    p_num = page_num + 1
    
    text = page.get_text().strip()
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    images = page.get_images()
    
    first_line = lines[0] if lines else "[NO TEXT]"
    last_line = lines[-1] if lines else "[NO TEXT]"
    
    # Check if page has images
    has_img = len(images) > 0
    img_info = f"({len(images)} img)" if has_img else ""
    
    # Check top/bottom image position if images exist
    top_img = False
    bottom_img = False
    if has_img:
        for img in page.get_image_info():
            bbox = img.get("bbox", (0, 0, 0, 0)) # x0, y0, x1, y1
            # Page height is typically ~842 pt
            if bbox[1] < 120: # near top margin
                top_img = True
            if bbox[3] > 750: # near bottom margin
                bottom_img = True
                
    warn = []
    if top_img:
        warn.append("WARN_TOP_IMG")
    if bottom_img:
        warn.append("WARN_BOTTOM_IMG")
    warn_str = f" *** {' '.join(warn)} ***" if warn else ""
    
    print(f"P{p_num:02d} {img_info:<8} | First: {first_line[:40]:<40} | Last: {last_line[:40]:<40}{warn_str}")

print("\n=== Detailed check for Section 2.2 and Section 5.2 ===")
for p_num in range(15, 23):
    page = doc[p_num - 1]
    print(f"\n--- PAGE {p_num} ---")
    lines = [l.strip() for l in page.get_text().split("\n") if l.strip()]
    print(f"Line count: {len(lines)}")
    if lines:
        print(f"  First 3 lines:\n    " + "\n    ".join(lines[:3]))
        print(f"  Last 3 lines:\n    " + "\n    ".join(lines[-3:]))
    imgs = page.get_images()
    print(f"  Images on page: {len(imgs)}")
    for info in page.get_image_info():
        print(f"    Image bbox: {info.get('bbox')}")

for p_num in range(29, 36):
    page = doc[p_num - 1]
    print(f"\n--- PAGE {p_num} ---")
    lines = [l.strip() for l in page.get_text().split("\n") if l.strip()]
    print(f"Line count: {len(lines)}")
    if lines:
        print(f"  First 3 lines:\n    " + "\n    ".join(lines[:3]))
        print(f"  Last 3 lines:\n    " + "\n    ".join(lines[-3:]))
    imgs = page.get_images()
    print(f"  Images on page: {len(imgs)}")
    for info in page.get_image_info():
        print(f"    Image bbox: {info.get('bbox')}")

