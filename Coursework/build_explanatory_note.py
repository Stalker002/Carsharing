# -*- coding: utf-8 -*-
"""
Main Builder Script for Carsharing Explanatory Note (Word .docx + Native PDF)
Strict compliance with GOST 7.32-2017, GOST 2.105-95, GOST 2.104-2006, and MRK BSUIR standards.
Topic: МОБИЛЬНОЕ ПРИЛОЖЕНИЕ ДЛЯ СЕРВИСА КРАТКОСРОЧНОЙ АРЕНДЫ АВТОМОБИЛЕЙ «CARSHARE»
"""
import os
import subprocess
import docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

import doc_content
import doc_section1
import doc_section2
import doc_section3_5
import doc_appendix_code

TEMPLATE_PATH = r"d:\Carsharing\Mobile\Курсовая.docx"
OUTPUT_PATH = r"d:\Carsharing\Mobile\Пояснительная_записка_Каршеринг.docx"
PDF_PATH = r"d:\Carsharing\Mobile\Пояснительная_записка_Каршеринг.pdf"
ASSETS_DIR = r"d:\Carsharing\Mobile\doc_assets"

ABSTRACT_NUM_PAREN_ID = 999
_num_counter = 100

def set_font(run, name="Times New Roman", size_pt=14, bold=False, italic=False, color_rgb=(0,0,0)):
    run.font.name = name
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = RGBColor(*color_rgb)
    rPr = run._element.get_or_add_rPr()
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:ascii'), name)
    rFonts.set(qn('w:hAnsi'), name)
    rFonts.set(qn('w:cs'), name)
    rFonts.set(qn('w:eastAsia'), name)
    rPr.append(rFonts)

def init_numbering_system(doc):
    """
    Initializes custom numbering in numbering.xml:
    Defines abstractNum 999 with format '1)', '2)', '3)' using Times New Roman 14 pt.
    """
    global _num_counter
    _num_counter = 100
    numbering_part = doc.part.numbering_part
    numbering_elm = numbering_part._element

    for ab in numbering_elm.findall(qn('w:abstractNum')):
        if ab.get(qn('w:abstractNumId')) == str(ABSTRACT_NUM_PAREN_ID):
            return

    abstract_num = OxmlElement('w:abstractNum')
    abstract_num.set(qn('w:abstractNumId'), str(ABSTRACT_NUM_PAREN_ID))

    multiLevelType = OxmlElement('w:multiLevelType')
    multiLevelType.set(qn('w:val'), 'hybridMultilevel')
    abstract_num.append(multiLevelType)

    lvl = OxmlElement('w:lvl')
    lvl.set(qn('w:ilvl'), '0')

    start = OxmlElement('w:start')
    start.set(qn('w:val'), '1')
    lvl.append(start)

    numFmt = OxmlElement('w:numFmt')
    numFmt.set(qn('w:val'), 'decimal')
    lvl.append(numFmt)

    lvlText = OxmlElement('w:lvlText')
    lvlText.set(qn('w:val'), '%1)')
    lvl.append(lvlText)

    lvlJc = OxmlElement('w:lvlJc')
    lvlJc.set(qn('w:val'), 'left')
    lvl.append(lvlJc)

    pPr = OxmlElement('w:pPr')
    ind = OxmlElement('w:ind')
    ind.set(qn('w:left'), '708')
    ind.set(qn('w:hanging'), '360')
    pPr.append(ind)
    lvl.append(pPr)

    rPr = OxmlElement('w:rPr')
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:ascii'), 'Times New Roman')
    rFonts.set(qn('w:hAnsi'), 'Times New Roman')
    rFonts.set(qn('w:cs'), 'Times New Roman')
    rPr.append(rFonts)
    sz = OxmlElement('w:sz')
    sz.set(qn('w:val'), '28') # 14 pt
    rPr.append(sz)
    szCs = OxmlElement('w:szCs')
    szCs.set(qn('w:val'), '28')
    rPr.append(szCs)
    lvl.append(rPr)

    abstract_num.append(lvl)

    first_num = numbering_elm.find(qn('w:num'))
    if first_num is not None:
        first_num.addprevious(abstract_num)
    else:
        numbering_elm.append(abstract_num)

def create_new_numbered_list(doc):
    """
    Allocates a brand new list instance in numbering.xml with explicit lvlOverride.
    Each numbered list gets its own unique numId and startOverride=1,
    guaranteeing numbering restarts from 1) with format 1), 2), 3)...
    """
    global _num_counter
    _num_counter += 1
    numbering_part = doc.part.numbering_part
    numbering_elm = numbering_part._element

    num = OxmlElement('w:num')
    num.set(qn('w:numId'), str(_num_counter))
    abId = OxmlElement('w:abstractNumId')
    abId.set(qn('w:val'), str(ABSTRACT_NUM_PAREN_ID))
    num.append(abId)

    lvlOverride = OxmlElement('w:lvlOverride')
    lvlOverride.set(qn('w:ilvl'), '0')
    startOverride = OxmlElement('w:startOverride')
    startOverride.set(qn('w:val'), '1')
    lvlOverride.append(startOverride)
    num.append(lvlOverride)

    numbering_elm.append(num)
    return _num_counter

def add_body_paragraph(doc, text, bold_prefix=None, indent_cm=1.25):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.first_line_indent = Cm(indent_cm)
    pf.line_spacing = 1.15
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        set_font(r_pre, "Times New Roman", 14, bold=True)
    
    r = p.add_run(text)
    set_font(r, "Times New Roman", 14, bold=False)
    return p

def add_list_item(doc, text, num_id=40, ilvl_val=0, indent_cm=1.25):
    """
    Adds a real Word native list item using numPr.
    num_id=40: Bullet dash list (–)
    num_id=(allocated_id): Numbered decimal list restarting at 1)
    """
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pPr = p._element.get_or_add_pPr()
    
    pStyle = OxmlElement('w:pStyle')
    pStyle.set(qn('w:val'), 'a3')
    pPr.append(pStyle)
    
    numPr = OxmlElement('w:numPr')
    ilvl = OxmlElement('w:ilvl')
    ilvl.set(qn('w:val'), str(ilvl_val))
    numId_elem = OxmlElement('w:numId')
    numId_elem.set(qn('w:val'), str(num_id))
    numPr.append(ilvl)
    numPr.append(numId_elem)
    pPr.append(numPr)
    
    ind = OxmlElement('w:ind')
    ind.set(qn('w:left'), '0')
    ind.set(qn('w:firstLine'), str(int(indent_cm * 567)))
    pPr.append(ind)
    
    spacing = OxmlElement('w:spacing')
    spacing.set(qn('w:line'), '276') # 1.15 line spacing
    spacing.set(qn('w:lineRule'), 'auto')
    spacing.set(qn('w:after'), '0')
    spacing.set(qn('w:before'), '0')
    pPr.append(spacing)
    
    clean_text = text.strip()
    if clean_text.startswith("–") or clean_text.startswith("-") or clean_text.startswith("•"):
        clean_text = clean_text[1:].strip()
        
    r = p.add_run(clean_text)
    set_font(r, "Times New Roman", 14)
    return p

def add_heading_1(doc, title, page_break=True):
    p = doc.add_paragraph(title, style='Heading 1')
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    if page_break:
        pf.page_break_before = True
    pf.first_line_indent = Cm(0)
    pf.line_spacing = 1.15
    pf.space_before = Pt(12)
    pf.space_after = Pt(12)
    for r in p.runs:
        set_font(r, "Times New Roman", 14, bold=True)
    return p

def add_heading_2(doc, title):
    p = doc.add_paragraph(title, style='Heading 2')
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.first_line_indent = Cm(1.25)
    pf.line_spacing = 1.15
    pf.space_before = Pt(12)
    pf.space_after = Pt(6)
    for r in p.runs:
        set_font(r, "Times New Roman", 14, bold=True)
    return p

def add_figure(doc, img_filename, caption_text, width_cm=16.0):
    """
    Inserts centered figure, centered caption (13 pt),
    and an empty paragraph (пробел) after the caption as requested by the user.
    """
    img_path = os.path.join(ASSETS_DIR, img_filename)
    if os.path.exists(img_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.first_line_indent = Cm(0)
        p_img.paragraph_format.space_before = Pt(6)
        p_img.paragraph_format.space_after = Pt(4)
        run_img = p_img.add_run()
        run_img.add_picture(img_path, width=Cm(width_cm))
        
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.first_line_indent = Cm(0)
        p_cap.paragraph_format.space_before = Pt(2)
        p_cap.paragraph_format.space_after = Pt(4)
        run_cap = p_cap.add_run(caption_text)
        set_font(run_cap, "Times New Roman", 13, bold=False)

        # Blank line (пробел) after figure and explanation
        p_space = doc.add_paragraph()
        p_space.paragraph_format.first_line_indent = Cm(0)
        p_space.paragraph_format.space_before = Pt(0)
        p_space.paragraph_format.space_after = Pt(0)
    else:
        print(f"Warning: image {img_path} not found!")

def set_gost_table_borders(table):
    """
    Sets clean, solid thin black borders (0.5 pt) compliant with standard table grid.
    """
    tblPr = table._element.xpath('w:tblPr')
    if tblPr:
        tblBorders = OxmlElement('w:tblBorders')
        for b_name in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
            border = OxmlElement(f'w:{b_name}')
            border.set(qn('w:val'), 'single')
            border.set(qn('w:sz'), '4') # 0.5 pt
            border.set(qn('w:space'), '0')
            border.set(qn('w:color'), 'auto')
            tblBorders.append(border)
        tblPr[0].append(tblBorders)

def set_table_gost_properties(table, col_widths):
    """
    Applies strict academic table rules:
    - NO background color/shading (clear/white)
    - cantSplit on every row
    - vertical alignment: center
    - explicit column widths
    - standard single line black border
    - font 14 pt, bold=False everywhere
    """
    set_gost_table_borders(table)
    
    for r_idx, row in enumerate(table.rows):
        trPr = row._element.get_or_add_trPr()
        trPr.append(OxmlElement('w:cantSplit'))
            
        for c_idx, cell in enumerate(row.cells):
            if c_idx < len(col_widths):
                cell.width = col_widths[c_idx]
            tcPr = cell._element.get_or_add_tcPr()
            vAlign = OxmlElement('w:vAlign')
            vAlign.set(qn('w:val'), 'center')
            tcPr.append(vAlign)
            
            # Ensure NO background shading exists
            for shd in tcPr.findall(qn('w:shd')):
                tcPr.remove(shd)

            # Compact, clean cell paragraph format
            for p_cell in cell.paragraphs:
                p_cell.paragraph_format.line_spacing = 1.0
                p_cell.paragraph_format.space_before = Pt(2)
                p_cell.paragraph_format.space_after = Pt(2)
                p_cell.paragraph_format.first_line_indent = Cm(0)

def add_table_1_1(doc):
    """
    Table 1.1: Сравнительный анализ систем каршеринга.
    Starts on a new page to fit completely without splitting.
    Headers + row of column numbers 1-5 + 8 data rows.
    Times New Roman 14 pt, bold=False everywhere, no shading.
    Succeeded by blank line.
    """
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_cap.paragraph_format.first_line_indent = Cm(0)
    p_cap.paragraph_format.page_break_before = True
    p_cap.paragraph_format.space_before = Pt(6)
    p_cap.paragraph_format.space_after = Pt(4)
    r_cap = p_cap.add_run("Таблица 1.1\u00A0– Сравнительный анализ систем каршеринга")
    set_font(r_cap, "Times New Roman", 14, bold=False)

    col_widths = [Cm(3.8), Cm(3.4), Cm(3.4), Cm(3.4), Cm(3.7)]
    headers = ["Критерий сравнения", "«Hello»", "«Anytime»", "«Multimotors»", "Разрабатываемый «CarShare»"]
    col_nums = ["1", "2", "3", "4", "5"]
    comp_data = [
        ["Платформа разработки", "Нативная (Kotlin / Swift)", "Нативная (Kotlin / Swift)", "Кроссплатформенная (Flutter)", ".NET MAUI (.NET 9) / C# 13"],
        ["Модели тарификации", "Поминутная, суточная", "Поминутная, часы, дни", "Поминутная, пакетная", "Поминутная, покилометровая, суточная"],
        ["Оплата через систему ЕРИП", "Отсутствует (только карта)", "Отсутствует (только карта)", "Отсутствует (только карта)", "Поддерживается (ЕРИП + Банковские карты)"],
        ["Оффлайн-кэширование телеметрии", "Ограниченное", "Ограниченное", "Базовое", "Полное (буферизация при потере связи)"],
        ["Фотофиксация повреждений (4 ракурса)", "Обязательная", "Обязательная", "По желанию", "Обязательная пошаговая (4 ракурса + дефекты)"],
        ["Поиск авто по категории (фильтрация)", "Базовый", "По моделям", "По категориям", "Реактивный по категориям и моделям"],
        ["Система промокодов и бонусов", "Поддерживается", "Поддерживается", "Поддерживается", "Поддерживается с моментальным пересчетом счета"],
        ["Архитектура клиентской части", "MVC / MVP", "VIPER / MVVM", "Bloc / Provider", "MVVM + CommunityToolkit.Mvvm + DI"]
    ]

    tbl = doc.add_table(rows=10, cols=5)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

    # Row 0: Headers
    for c_idx, h_text in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.text = h_text
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_font(cell.paragraphs[0].runs[0], "Times New Roman", 14, bold=False)

    # Row 1: Column numbers
    for c_idx, num_str in enumerate(col_nums):
        cell = tbl.cell(1, c_idx)
        cell.text = num_str
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_font(cell.paragraphs[0].runs[0], "Times New Roman", 14, bold=False)

    # Rows 2-9: Data
    for r_idx, row_data in enumerate(comp_data, start=2):
        for c_idx, cell_text in enumerate(row_data):
            cell = tbl.cell(r_idx, c_idx)
            cell.text = cell_text
            align = WD_ALIGN_PARAGRAPH.CENTER if c_idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
            cell.paragraphs[0].alignment = align
            set_font(cell.paragraphs[0].runs[0], "Times New Roman", 14, bold=False)

    set_table_gost_properties(tbl, col_widths)

    # Blank line after table
    p_sp2 = doc.add_paragraph()
    p_sp2.paragraph_format.first_line_indent = Cm(0)
    p_sp2.paragraph_format.space_before = Pt(0)
    p_sp2.paragraph_format.space_after = Pt(0)

def add_table_4_1(doc):
    """
    Table 4.1: Тесты мобильного приложения with GOST continuation split:
    - Starts on a fresh page so Part 1 fills its page cleanly
    - Blank line before table
    - Таблица 4.1 – Тесты мобильного приложения
    - Part 1 table: headers + row of numbers 1-3 + 5 test cases
    - Page break
    - Blank line
    - Продолжение таблицы 4.1
    - Part 2 table: row of numbers 1-3 ONLY + 6 remaining test cases
    - Blank line after table before summary text
    """
    # 1. Caption Part 1 (starts cleanly at top of page)
    p_cap1 = doc.add_paragraph()
    p_cap1.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_cap1.paragraph_format.first_line_indent = Cm(0)
    p_cap1.paragraph_format.page_break_before = True
    p_cap1.paragraph_format.space_before = Pt(6)
    p_cap1.paragraph_format.space_after = Pt(4)
    r_cap1 = p_cap1.add_run("Таблица 4.1\u00A0– Тесты мобильного приложения")
    set_font(r_cap1, "Times New Roman", 14, bold=False)

    col_widths = [Cm(4.2), Cm(6.7), Cm(6.8)]
    headers = ["Тестируемая операция", "Ожидаемый результат", "Полученный результат"]
    col_nums = ["1", "2", "3"]

    part1_rows = [
        ("Регистрация нового пользователя",
         "При отправке данных на API /api/auth/register должна создаться запись в БД и присвоиться уникальный ID",
         "После отправки данных запись в базе данных была создана, пользователь получил уникальный ID"),
        ("Авторизация пользователя",
         "При вводе корректных данных API /api/auth/login должен вернуть данные профиля и осуществить вход",
         "После ввода данных профиль успешно загрузился, был осуществлен вход в основную часть приложения"),
        ("Загрузка профиля при запуске",
         "При обращении к /api/user/{id} должны отобразиться актуальные данные аккаунта пользователя",
         "Запрос к API вернул корректные данные, информация в профиле отобразилась в полном объеме"),
        ("Отображение категорий автомобилей",
         "При обращении к /api/cars/categories должен загрузиться и отобразиться список категорий авто",
         "Список категорий автомобилей успешно загрузился и отобразился в соответствующем меню"),
        ("Просмотр авто определенной категории",
         "При выборе категории запрос /api/cars/category/{id} должен вернуть перечень автомобилей данной группы",
         "После выбора категории отобразился корректный перечень машин, принадлежащих данной группе")
    ]

    tbl1 = doc.add_table(rows=7, cols=3)
    tbl1.alignment = WD_TABLE_ALIGNMENT.CENTER

    # Row 0: Headers
    for c_idx, h_text in enumerate(headers):
        cell = tbl1.cell(0, c_idx)
        cell.text = h_text
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_font(cell.paragraphs[0].runs[0], "Times New Roman", 14, bold=False)

    # Row 1: Column numbers
    for c_idx, num_str in enumerate(col_nums):
        cell = tbl1.cell(1, c_idx)
        cell.text = num_str
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_font(cell.paragraphs[0].runs[0], "Times New Roman", 14, bold=False)

    # Rows 2-6: Data
    for r_idx, row_data in enumerate(part1_rows, start=2):
        for c_idx, cell_text in enumerate(row_data):
            cell = tbl1.cell(r_idx, c_idx)
            cell.text = cell_text
            align = WD_ALIGN_PARAGRAPH.CENTER if c_idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
            cell.paragraphs[0].alignment = align
            set_font(cell.paragraphs[0].runs[0], "Times New Roman", 14, bold=False)

    set_table_gost_properties(tbl1, col_widths)

    # 2. Continuation caption (starts cleanly at top of next page)
    p_cont = doc.add_paragraph()
    p_cont.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_cont.paragraph_format.first_line_indent = Cm(0)
    p_cont.paragraph_format.page_break_before = True
    p_cont.paragraph_format.space_before = Pt(6)
    p_cont.paragraph_format.space_after = Pt(4)
    r_cont = p_cont.add_run("Продолжение таблицы 4.1")
    set_font(r_cont, "Times New Roman", 14, bold=False)

    part2_rows = [
        ("Поиск авто по ключевому слову",
         "При вводе запроса в строку поиска должны отображаться подходящие модели",
         "После ввода ключевого слова в поисковой выдаче отобразились искомые автомобили"),
        ("Просмотр карточки автомобиля",
         "При клике на маркер авто должны открыться технические характеристики и тарифы",
         "Карточка авто открыта, выведены фотографии, параметры и доступные тарифы"),
        ("Бронирование автомобиля",
         "При выборе тарифа и подтверждении бронирования должен включиться бесплатный таймер 20 минут",
         "Бронь создана на сервере, открыт экран с обратным отсчетом 20:00"),
        ("Предрейсовая фотоприемка",
         "При нажатии «Начать осмотр» должны фиксироваться 4 ракурса фотографий кузова машины",
         "Все 4 фотографии кузова сохранены, кнопка «Начать поездку» разблокирована"),
        ("Старт активной поездки и трекинг",
         "При нажатии «Начать поездку» должны открыться замки, а координаты передаваться каждые 12 секунд",
         "Дверные замки разблокированы, телеметрия успешно передается на сервер"),
        ("Завершение аренды и оплата счета",
         "При нажатии «Завершить поездку» замки должны заблокироваться и сформироваться счет",
         "Замки заблокированы, поездка завершена, проведена оплата через карту / ЕРИП")
    ]

    tbl2 = doc.add_table(rows=7, cols=3)
    tbl2.alignment = WD_TABLE_ALIGNMENT.CENTER

    # Row 0: Column numbers ONLY!
    for c_idx, num_str in enumerate(col_nums):
        cell = tbl2.cell(0, c_idx)
        cell.text = num_str
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_font(cell.paragraphs[0].runs[0], "Times New Roman", 14, bold=False)

    # Rows 1-6: Data
    for r_idx, row_data in enumerate(part2_rows, start=1):
        for c_idx, cell_text in enumerate(row_data):
            cell = tbl2.cell(r_idx, c_idx)
            cell.text = cell_text
            align = WD_ALIGN_PARAGRAPH.CENTER if c_idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
            cell.paragraphs[0].alignment = align
            set_font(cell.paragraphs[0].runs[0], "Times New Roman", 14, bold=False)

    set_table_gost_properties(tbl2, col_widths)

    # 5. Blank line after table before summary text
    p_sp3 = doc.add_paragraph()
    p_sp3.paragraph_format.first_line_indent = Cm(0)
    p_sp3.paragraph_format.space_before = Pt(0)
    p_sp3.paragraph_format.space_after = Pt(0)

def update_title_and_stamp(doc, page_count=52):
    """
    Updates Title Page and ESKD stamp on Page 2 in place.
    Preserves exact paragraph spacing, outer border frame, and stamp elements.
    """
    # 1. Title Page updates
    p_title = doc.paragraphs[11]
    p_title.text = "МОБИЛЬНОЕ ПРИЛОЖЕНИЕ ДЛЯ СЕРВИСА КРАТКОСРОЧНОЙ АРЕНДЫ АВТОМОБИЛЕЙ «CARSHARE»"
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in p_title.runs:
        set_font(r, "Times New Roman", 14, bold=True)

    p_author = doc.paragraphs[23]
    p_author.text = "___________________/М.В. Колупаев/"
    p_author.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for r in p_author.runs:
        set_font(r, "Times New Roman", 14, bold=False)

    # 2. ESKD Stamp updates in Child 33
    c33 = doc._element.body[33]
    for t in c33.findall('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t'):
        if t.text:
            if 'Буракова' in t.text:
                t.text = t.text.replace('Буракова', 'Колупаев')
            if 'Мобильное приложение для взаимодействия с системой умных покупок' in t.text:
                t.text = t.text.replace(
                    'Мобильное приложение для взаимодействия с системой умных покупок',
                    'Мобильное приложение сервиса каршеринга «CarShare»'
                )
            if t.text == '43' or (t.text.isdigit() and len(t.text) in [2, 3]):
                t.text = str(page_count)

def build_document(estimated_pages=52):
    print(f"Loading template from {TEMPLATE_PATH}...")
    doc = docx.Document(TEMPLATE_PATH)
    
    # Initialize custom numbering system for restarted 1) lists
    init_numbering_system(doc)
    
    # Update Title Page and Stamp
    update_title_and_stamp(doc, page_count=estimated_pages)
    
    # Clear old body elements starting after TOC (Child 34) while preserving trailing sectPr
    body = doc._element.body
    to_remove = [body[i] for i in range(35, len(body) - 1)]
    for child in to_remove:
        body.remove(child)
            
    print("Template body preserved (Title + TOC + Stamp), appending content...")
    
    # 1. Introduction (starts on Page 3 right after Section 1 break)
    add_heading_1(doc, "Введение", page_break=False)
    for para in doc_content.INTRODUCTION_PARAGRAPHS:
        add_body_paragraph(doc, para)
    for task in doc_content.INTRODUCTION_TASKS:
        add_list_item(doc, task, num_id=40)
    
    # 2. Section 1: Постановка задачи
    add_heading_1(doc, doc_section1.SECTION_1_TITLE)
    
    # 1.1 Описание предметной области
    add_heading_2(doc, doc_section1.SEC_1_1_TITLE)
    for p in doc_section1.SEC_1_1_PARAS_1:
        add_body_paragraph(doc, p)
    for st in doc_section1.SEC_1_1_STAGES:
        add_list_item(doc, st, num_id=40)
    for p in doc_section1.SEC_1_1_PARAS_2:
        add_body_paragraph(doc, p)
    for eff in doc_section1.SEC_1_1_EFFECTS:
        add_list_item(doc, eff, num_id=40)
        
    # 1.2 Анализ существующих решений
    add_heading_2(doc, doc_section1.SEC_1_2_TITLE)
    for p in doc_section1.SEC_1_2_TEXT_INTRO:
        add_body_paragraph(doc, p)
        
    # 1.2.1 «Hello»
    for p in doc_section1.SEC_1_2_HELLO:
        add_body_paragraph(doc, p)
    add_figure(doc, "fig_1_1_hello.png", "Рисунок 1.1\u00A0– Интерфейс сервиса «Hello»", width_cm=5.5)
    add_body_paragraph(doc, "Достоинства сервиса «Hello»:")
    for pro in doc_section1.SEC_1_2_HELLO_PROS:
        add_list_item(doc, pro, num_id=40)
    add_body_paragraph(doc, "Недостатки сервиса «Hello»:")
    for con in doc_section1.SEC_1_2_HELLO_CONS:
        add_list_item(doc, con, num_id=40)
        
    # 1.2.2 «Anytime»
    for p in doc_section1.SEC_1_2_ANYTIME:
        add_body_paragraph(doc, p)
    add_figure(doc, "fig_1_2_anytime.png", "Рисунок 1.2\u00A0– Интерфейс сервиса «Anytime»", width_cm=5.5)
    add_body_paragraph(doc, "Достоинства сервиса «Anytime»:")
    for pro in doc_section1.SEC_1_2_ANYTIME_PROS:
        add_list_item(doc, pro, num_id=40)
    add_body_paragraph(doc, "Недостатки сервиса «Anytime»:")
    for con in doc_section1.SEC_1_2_ANYTIME_CONS:
        add_list_item(doc, con, num_id=40)
        
    # 1.2.3 «Multimotors»
    for p in doc_section1.SEC_1_2_MULTIMOTORS:
        add_body_paragraph(doc, p)
    add_figure(doc, "fig_1_3_multimotors.png", "Рисунок 1.3\u00A0– Интерфейс сервиса «Multimotors»", width_cm=5.5)
    add_body_paragraph(doc, "Достоинства сервиса «Multimotors»:")
    for pro in doc_section1.SEC_1_2_MULTIMOTORS_PROS:
        add_list_item(doc, pro, num_id=40)
    add_body_paragraph(doc, "Недостатки сервиса «Multimotors»:")
    for con in doc_section1.SEC_1_2_MULTIMOTORS_CONS:
        add_list_item(doc, con, num_id=40)
        
    # Выводы по 1.2
    for p in doc_section1.SEC_1_2_CONCLUSION:
        add_body_paragraph(doc, p)
            
    # Таблица 1.1: Сравнительный анализ (GOST 7.32-2017)
    add_table_1_1(doc)
    
    # 1.3 Архитектура данных и способы их хранения
    add_heading_2(doc, doc_section1.SEC_1_3_TITLE)
    for p in doc_section1.SEC_1_3_PARAS_1:
        add_body_paragraph(doc, p)
    for inp in doc_section1.SEC_1_3_INPUTS:
        add_list_item(doc, inp, num_id=40)
    for p in doc_section1.SEC_1_3_PARAS_2:
        add_body_paragraph(doc, p)
    for out in doc_section1.SEC_1_3_OUTPUTS:
        add_list_item(doc, out, num_id=40)
    for p in doc_section1.SEC_1_3_PARAS_3:
        add_body_paragraph(doc, p)
    for cst in doc_section1.SEC_1_3_CONSTS:
        add_list_item(doc, cst, num_id=40)
    for p in doc_section1.SEC_1_3_PARAS_4:
        add_body_paragraph(doc, p)
        
    # 1.4 Основные функциональные возможности
    add_heading_2(doc, doc_section1.SEC_1_4_TITLE)
    for p in doc_section1.SEC_1_4_PARAS_1:
        add_body_paragraph(doc, p)
    for mod in doc_section1.SEC_1_4_MODULES:
        add_list_item(doc, mod, num_id=40)

    # 3. Section 2: Проектирование задачи
    add_heading_1(doc, doc_section2.SECTION_2_TITLE)
    
    # 2.1 Алгоритм решения задачи
    add_heading_2(doc, doc_section2.SEC_2_1_TITLE)
    for p in doc_section2.SEC_2_1_PARAS_1:
        add_body_paragraph(doc, p)
    add_figure(doc, "fig_2_1_algorithm.png", "Рисунок 2.1\u00A0– Схема алгоритма процесса аренды автомобиля", width_cm=16.0)
    for st in doc_section2.SEC_2_1_STEPS:
        add_list_item(doc, st, num_id=40)
    for p in doc_section2.SEC_2_1_PARAS_2:
        add_body_paragraph(doc, p)
        
    # 2.2 Логическое моделирование
    add_heading_2(doc, doc_section2.SEC_2_2_TITLE)
    for p in doc_section2.SEC_2_2_PARAS_1:
        add_body_paragraph(doc, p)
    add_figure(doc, "fig_2_2_use_case.png", "Рисунок 2.2\u00A0– Диаграмма прецедентов (Use Case) системы «CarShare»", width_cm=16.0)
    for uc in doc_section2.SEC_2_2_CASES:
        add_list_item(doc, uc, num_id=40)
    for p in doc_section2.SEC_2_2_PARAS_2:
        add_body_paragraph(doc, p)
    add_figure(doc, "fig_2_3_activity.png", "Рисунок 2.3\u00A0– Диаграмма деятельности (Activity Diagram) сессии аренды", width_cm=16.0)
        
    # 2.3 Выбор технологий и инструментов
    add_heading_2(doc, doc_section2.SEC_2_3_TITLE)
    for p in doc_section2.SEC_2_3_PARAS_1:
        add_body_paragraph(doc, p)
    add_figure(doc, "fig_2_4_ide.png", "Рисунок 2.4\u00A0– Интегрированная среда разработки Visual Studio", width_cm=15.0)
    for f in doc_section2.SEC_2_3_FACTORS:
        add_list_item(doc, f, num_id=40)
    for p in doc_section2.SEC_2_3_PARAS_2:
        add_body_paragraph(doc, p)
    add_figure(doc, "fig_2_5_pgadmin.png", "Рисунок 2.5\u00A0– Среда администрирования баз данных pgAdmin 4", width_cm=15.0)
        
    # 2.4 Разработка пользовательского интерфейса
    add_heading_2(doc, doc_section2.SEC_2_4_TITLE)
    for p in doc_section2.SEC_2_4_PARAS_1:
        add_body_paragraph(doc, p)
    for princ in doc_section2.SEC_2_4_PRINCIPLES:
        add_list_item(doc, princ, num_id=40)

    # 4. Section 3: Программная реализация
    add_heading_1(doc, doc_section3_5.SECTION_3_TITLE)
    
    # 3.1 Физическая структура
    add_heading_2(doc, doc_section3_5.SEC_3_1_TITLE)
    for p in doc_section3_5.SEC_3_1_PARAS_1:
        add_body_paragraph(doc, p)
    add_figure(doc, "fig_3_1_project_structure.png", "Рисунок 3.1\u00A0– Физическая структура проекта CarsharingMobile в обозревателе решений", width_cm=15.0)
    
    # Native numbered list restarting at 1) for directories
    list_dir_id = create_new_numbered_list(doc)
    for d in doc_section3_5.SEC_3_1_DIRS:
        add_list_item(doc, d, num_id=list_dir_id)
        
    # 3.2 Описание разработанных классов
    add_heading_2(doc, doc_section3_5.SEC_3_2_TITLE)
    for p in doc_section3_5.SEC_3_2_TEXT:
        add_body_paragraph(doc, p)

    # 5. Section 4: Тестирование
    add_heading_1(doc, doc_section3_5.SECTION_4_TITLE)
    for p in doc_section3_5.SEC_4_PARAS_1:
        add_body_paragraph(doc, p)
        
    # Table 4.1 with explicit continuation across pages
    add_table_4_1(doc)
    
    for p in doc_section3_5.SEC_4_PARAS_2:
        add_body_paragraph(doc, p)
        
    # Numbered list for testing conclusions: Restarting list 1)
    list_test_id = create_new_numbered_list(doc)
    for c in doc_section3_5.SEC_4_CONCLUSIONS:
        add_list_item(doc, c, num_id=list_test_id)

    # 6. Section 5: Применение программы
    add_heading_1(doc, doc_section3_5.SECTION_5_TITLE)
    
    # 5.1 Назначение, сферы использования и условия применения
    add_heading_2(doc, doc_section3_5.SEC_5_1_TITLE)
    for p in doc_section3_5.SEC_5_1_PARAS_1:
        add_body_paragraph(doc, p)
    for req in doc_section3_5.SEC_5_1_REQ:
        add_list_item(doc, req, num_id=40)
    for p in doc_section3_5.SEC_5_1_PARAS_2:
        add_body_paragraph(doc, p)
        
    # 5.2 Руководство пользователя
    add_heading_2(doc, doc_section3_5.SEC_5_2_TITLE)
    for p in doc_section3_5.SEC_5_2_PARAS_1:
        add_body_paragraph(doc, p)
        
    step_figs = [
        ("fig_5_1_auth_flow.png", "Рисунок 5.1\u00A0– Экран авторизации в мобильном клиенте"),
        ("fig_5_2_registration.png", "Рисунок 5.2\u00A0– Экран регистрации и верификации"),
        ("fig_5_3_map_view.png", "Рисунок 5.3\u00A0– Главный экран интерактивной карты"),
        ("fig_5_4_car_card.png", "Рисунок 5.4\u00A0– Панель экспресс-информации об автомобиле"),
        ("fig_5_5_booking.png", "Рисунок 5.5\u00A0– Карточка характеристик автомобиля и выбор тарифа"),
        ("fig_5_6_current_trip.png", "Рисунок 5.6\u00A0– Экран мониторинга активной поездки"),
        ("fig_5_7_billing.png", "Рисунок 5.7\u00A0– Экран формирования и оплаты счета"),
        ("fig_5_8_profile_docs.png", "Рисунок 5.8\u00A0– Экран личного кабинета и документов"),
        ("fig_5_9_trip_history.png", "Рисунок 5.9\u00A0– Экран истории завершенных поездок"),
        ("fig_5_10_logout_dialog.png", "Рисунок 5.10\u00A0– Диалоговое окно выхода из учетной записи")
    ]
    
    for idx, step_text in enumerate(doc_section3_5.SEC_5_2_STEPS):
        add_body_paragraph(doc, step_text)
        if idx < len(step_figs):
            img_file, caption = step_figs[idx]
            add_figure(doc, img_file, caption, width_cm=6.5)
            
    # 7. Заключение
    add_heading_1(doc, "Заключение")
    for p in doc_section3_5.CONCLUSION_PARAGRAPHS_1:
        add_body_paragraph(doc, p)
        
    # Native numbered list for conclusion results: Restarting list 1)
    list_concl_id = create_new_numbered_list(doc)
    for res in doc_section3_5.CONCLUSION_RESULTS:
        add_list_item(doc, res, num_id=list_concl_id)
        
    for p in doc_section3_5.CONCLUSION_PARAGRAPHS_2:
        add_body_paragraph(doc, p)
        
    # 8. Список использованных источников (ГОСТ 7.1-2003 / ГОСТ 7.82-2001)
    add_heading_1(doc, "Список использованных источников")
    for r in doc_section3_5.REFERENCES:
        p_ref = doc.add_paragraph()
        p_ref.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_ref.paragraph_format.first_line_indent = Cm(1.25)
        p_ref.paragraph_format.line_spacing = 1.15
        p_ref.paragraph_format.space_before = Pt(2)
        p_ref.paragraph_format.space_after = Pt(2)
        r_run = p_ref.add_run(r)
        set_font(r_run, "Times New Roman", 13)
        
    # 9. Приложение А (ГОСТ 2.105-95)
    add_heading_1(doc, "Приложение А (обязательное) Текст программы")
    p_inf = doc.add_paragraph()
    p_inf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inf.paragraph_format.first_line_indent = Cm(0)
    p_inf.paragraph_format.space_after = Pt(2)
    r_inf = p_inf.add_run("(информационное)")
    set_font(r_inf, "Times New Roman", 13, italic=True)
    
    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.first_line_indent = Cm(0)
    p_sub.paragraph_format.space_after = Pt(14)
    r_sub = p_sub.add_run("Текст программы")
    set_font(r_sub, "Times New Roman", 14, bold=True)
    
    for list_idx, (title, rel_path) in enumerate(doc_appendix_code.APPENDIX_CLASSES, start=1):
        p_ct = doc.add_paragraph()
        p_ct.paragraph_format.first_line_indent = Cm(1.25)
        p_ct.paragraph_format.space_before = Pt(14)
        p_ct.paragraph_format.space_after = Pt(4)
        r_ct = p_ct.add_run(f"Листинг А.{list_idx}\u00A0– {title}")
        set_font(r_ct, "Times New Roman", 13, bold=True)
        
        snippet = doc_appendix_code.get_code_snippet(rel_path, max_lines=75)
        
        for code_line in snippet.splitlines():
            p_code = doc.add_paragraph()
            p_code.paragraph_format.first_line_indent = Cm(0)
            p_code.paragraph_format.left_indent = Cm(0.5)
            p_code.paragraph_format.line_spacing = 1.0
            p_code.paragraph_format.space_before = Pt(0)
            p_code.paragraph_format.space_after = Pt(0)
            display_line = code_line if code_line.strip() else " "
            r_c = p_code.add_run(display_line)
            set_font(r_c, "Consolas", 9.0)
        
    print(f"Saving final document to {OUTPUT_PATH}...")
    doc.save(OUTPUT_PATH)
    print("SUCCESS: Document built successfully with full GOST compliance!")
    return doc

def run_conversion():
    print("Exporting document to native PDF via Microsoft Word...")
    try:
        ps_cmd = [
            "powershell", "-ExecutionPolicy", "Bypass", "-File",
            r"d:\Carsharing\Mobile\convert_to_pdf.ps1",
            "-DocxPath", OUTPUT_PATH,
            "-PdfPath", PDF_PATH
        ]
        res = subprocess.run(ps_cmd, capture_output=True, text=True)
        print("PDF export output:", res.stdout.strip())
        
        actual_pages = 0
        for line in res.stdout.splitlines():
            if "TOTAL_PAGES:" in line:
                actual_pages = int(line.split("TOTAL_PAGES:")[-1].strip())
                print(f"Detected exact page count from Word: {actual_pages}")
                break
                
        if res.returncode == 0 and os.path.exists(PDF_PATH):
            print(f"SUCCESS: PDF generated at {PDF_PATH} ({os.path.getsize(PDF_PATH):,} bytes)")
            return actual_pages
        else:
            print("PDF export stderr:", res.stderr.strip())
            return None
    except Exception as e:
        print(f"PDF export error: {e}")
        return None

def main():
    # Pass 1: Build document with preliminary page count
    build_document(estimated_pages=52)
    actual_pages = run_conversion()
    
    # Pass 2: If page count differs from estimate, re-stamp with exact sheet count
    if actual_pages and actual_pages != 52:
        print(f"Re-stamping document with exact sheet count: {actual_pages}...")
        build_document(estimated_pages=actual_pages)
        run_conversion()
        print(f"Final document synchronized with exact sheet count: {actual_pages}")

if __name__ == "__main__":
    main()
