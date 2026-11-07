import fitz

doc = fitz.open(r"d:\Carsharing\Mobile\Пояснительная_записка_Каршеринг.pdf")

print(f"=== Total pages: {len(doc)} ===")

for p_num in range(1, len(doc) + 1):
    page = doc[p_num - 1]
    imgs = page.get_images()
    if not imgs:
        continue
    
    # Skip Title and TOC
    if p_num <= 2:
        continue
        
    text = page.get_text()
    lines = [l.strip() for l in text.split("\n") if l.strip() and not l.strip().isdigit()]
    
    img_infos = page.get_image_info()
    print(f"\nPAGE {p_num}: {len(img_infos)} images, {len(lines)} text lines")
    
    for idx, info in enumerate(img_infos):
        bbox = info.get("bbox")
        print(f"  Img #{idx+1} bbox: y0={bbox[1]:.1f}, y1={bbox[3]:.1f}")
        
    first_img_y0 = min(info.get("bbox")[1] for info in img_infos)
    last_img_y1 = max(info.get("bbox")[3] for info in img_infos)
    
    print(f"  First text line: {lines[0] if lines else 'NONE'}")
    print(f"  Last text line:  {lines[-1] if lines else 'NONE'}")
    
    has_text_above = False
    for b in page.get_text("blocks"):
        if b[4].strip() and not b[4].strip().isdigit():
            if b[1] < first_img_y0 - 5:
                has_text_above = True
                print(f"  Text above img: '{b[4].strip()[:40]}...' (y={b[1]:.1f})")
                break
                
    has_text_below = False
    for b in page.get_text("blocks"):
        if b[4].strip() and not b[4].strip().isdigit():
            if b[1] > last_img_y1 + 25:
                has_text_below = True
                print(f"  Text below img: '{b[4].strip()[:40]}...' (y={b[1]:.1f})")
                break
                
    status_above = "OK (text above)" if has_text_above else "FAIL (STARTS WITH IMAGE!)"
    status_below = "OK (text below)" if has_text_below else "FAIL (ENDS WITH IMAGE/CAPTION!)"
    print(f"  STATUS: Top: {status_above} | Bottom: {status_below}")

