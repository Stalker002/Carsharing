import os
import json
import shutil
import subprocess
import build_explanatory_note

def clean_word_resiliency():
    import winreg
    try:
        k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Office\16.0\Word\Resiliency\DocumentRecovery', 0, winreg.KEY_ALL_ACCESS)
        subkeys = winreg.QueryInfoKey(k)[0]
        names = [winreg.EnumKey(k, i) for i in range(subkeys)]
        for n in names:
            try:
                winreg.DeleteKey(k, n)
            except Exception:
                pass
    except Exception:
        pass

def run():
    pagemap_path = r"d:\Carsharing\Mobile\pagemap.json"
    ascii_docx = r"d:\Carsharing\Mobile\carshare.docx"
    ascii_pdf = r"d:\Carsharing\Mobile\carshare.pdf"
    target_docx = r"d:\Carsharing\Mobile\Пояснительная_записка_Каршеринг.docx"
    target_pdf = r"d:\Carsharing\Mobile\Пояснительная_записка_Каршеринг.pdf"

    clean_word_resiliency()

    # Pass 1: Build draft to extract page numbers
    page_map = {}
    if os.path.exists(pagemap_path):
        with open(pagemap_path, "r", encoding="utf-8-sig") as f:
            page_map = json.load(f)
    total_pages = int(page_map.get("total_pages", 46))
    
    print(f"=== Pass 1: Building draft document (est. {total_pages} pages) ===")
    doc = build_explanatory_note.build_document(estimated_pages=total_pages, page_map=page_map)
    doc.save(ascii_docx)
    
    print("=== Scanning page map from Word COM ===")
    scan_cmd = [
        "powershell", "-ExecutionPolicy", "Bypass", "-File",
        r"d:\Carsharing\Mobile\get_page_map.ps1",
        "-DocxPath", ascii_docx,
        "-OutJsonPath", pagemap_path
    ]
    res_scan = subprocess.run(scan_cmd, capture_output=True, text=True)
    print(res_scan.stdout)
    if res_scan.stderr:
        print("SCAN STDERR:", res_scan.stderr)

    with open(pagemap_path, "r", encoding="utf-8-sig") as f:
        page_map = json.load(f)
    total_pages = int(page_map.get("total_pages", total_pages))
    print(f"Updated page map from Word COM ({total_pages} pages):", page_map)

    # Pass 2: Re-build synchronized document with exact page numbers
    print(f"=== Pass 2: Building synchronized document with {total_pages} pages ===")
    doc = build_explanatory_note.build_document(estimated_pages=total_pages, page_map=page_map)
    doc.save(ascii_docx)

    print("=== Exporting to PDF via Word COM ===")
    ps_cmd = [
        "powershell", "-ExecutionPolicy", "Bypass", "-File",
        r"d:\Carsharing\Mobile\convert_to_pdf.ps1",
        "-DocxPath", ascii_docx,
        "-PdfPath", ascii_pdf
    ]
    res = subprocess.run(ps_cmd, capture_output=True, text=True)
    print(res.stdout)
    if res.stderr:
        print("PDF STDERR:", res.stderr)
        
    clean_word_resiliency()

    if os.path.exists(ascii_pdf):
        print(f"PDF successfully generated ({os.path.getsize(ascii_pdf):,} bytes)!")
        try:
            shutil.copy2(ascii_docx, target_docx)
            print(f"Copied to target file: {target_docx}")
        except PermissionError:
            print(f"Notice: {target_docx} is currently locked by Word. Please close Word to allow overwriting.")
        shutil.copy2(ascii_docx, r"d:\Carsharing\Mobile\Пояснительная_записка_Каршеринг_Обновленная.docx")
        print("Updated: d:\\Carsharing\\Mobile\\Пояснительная_записка_Каршеринг_Обновленная.docx")
            
        try:
            shutil.copy2(ascii_pdf, target_pdf)
            print(f"Copied to target file: {target_pdf}")
        except PermissionError:
            print(f"Notice: {target_pdf} is currently locked by PDF viewer.")
        shutil.copy2(ascii_pdf, r"d:\Carsharing\Mobile\Пояснительная_записка_Каршеринг_Обновленная.pdf")
        print("Updated: d:\\Carsharing\\Mobile\\Пояснительная_записка_Каршеринг_Обновленная.pdf")
            
        if os.path.exists(ascii_docx):
            os.remove(ascii_docx)
        if os.path.exists(ascii_pdf):
            os.remove(ascii_pdf)
        clean_word_resiliency()
        print("Cleaned up temporary ASCII files and resiliency registry. Build complete!")
    else:
        print("ERROR: PDF was not generated!")

if __name__ == "__main__":
    run()
