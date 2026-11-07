import os
from PIL import Image, ImageDraw, ImageFont

ASSETS_DIR = r"d:\Carsharing\Mobile\doc_assets"
os.makedirs(ASSETS_DIR, exist_ok=True)

def get_font(size, bold=False):
    font_name = "arialbd.ttf" if bold else "arial.ttf"
    try:
        return ImageFont.truetype(font_name, size)
    except:
        return ImageFont.load_default()

def draw_centered_text(draw, center, text, font, fill="#000000", line_height=14):
    lines = text.split("\n")
    total_h = len(lines) * line_height
    start_y = center[1] - total_h // 2
    for i, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=font)
        w = bbox[2] - bbox[0]
        x = center[0] - w // 2
        y = start_y + i * line_height
        draw.text((x, y), line, font=font, fill=fill)

def gen_algorithm_image3_style():
    """
    Generates fig_2_1_algorithm.png matching Image 3 (media_1793634060913_b2b38331.png):
    - Blocks with numbers: 1, 2, 3...
    - NO ARROWS on lines ('без стрелочек')
    - Pure black & white
    - Clean orthogonal routing
    """
    W, H = 1000, 680
    img = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    def draw_oval(box, num, text):
        draw.rounded_rectangle(box, radius=18, fill="#FFFFFF", outline="#000000", width=1)
        cx = (box[0] + box[2]) // 2
        cy = (box[1] + box[3]) // 2
        full_text = f"{num}. {text}"
        draw_centered_text(draw, (cx, cy), full_text, get_font(10, bold=False), "#000000", line_height=14)

    def draw_rect(box, num, text):
        draw.rectangle(box, fill="#FFFFFF", outline="#000000", width=1)
        cx = (box[0] + box[2]) // 2
        cy = (box[1] + box[3]) // 2
        full_text = f"{num}\n{text}"
        draw_centered_text(draw, (cx, cy), full_text, get_font(9, bold=False), "#000000", line_height=12)

    def draw_rhomb(box, num, text):
        x1, y1, x2, y2 = box
        xm = (x1 + x2) // 2
        ym = (y1 + y2) // 2
        pts = [(xm, y1), (x2, ym), (xm, y2), (x1, ym)]
        draw.polygon(pts, fill="#FFFFFF", outline="#000000", width=1)
        full_text = f"{num}\n{text}"
        draw_centered_text(draw, (xm, ym), full_text, get_font(9, bold=False), "#000000", line_height=12)

    def draw_parall(box, num, text, skew=12):
        x1, y1, x2, y2 = box
        pts = [(x1 + skew, y1), (x2, y1), (x2 - skew, y2), (x1, y2)]
        draw.polygon(pts, fill="#FFFFFF", outline="#000000", width=1)
        cx = (x1 + x2) // 2
        cy = (y1 + y2) // 2
        full_text = f"{num}\n{text}"
        draw_centered_text(draw, (cx, cy), full_text, get_font(9, bold=False), "#000000", line_height=12)

    # 3-Column Layout with NO ARROWS
    # Column 1 (Auth & Booking): cx = 150
    # Column 2 (Active Trip & Inspection): cx = 480
    # Column 3 (Billing & Payment): cx = 810

    # --- COLUMN 1: Initialisation & Booking ---
    # 1. Start
    draw_oval((85, 20, 215, 55), "1", "Начало")
    draw.line([(150, 55), (150, 85)], fill="#000000", width=1)

    # 2. Check Auth
    draw_rhomb((60, 85, 240, 145), "2", "Пользователь\nавторизован?")
    
    # Branch: No -> Login / Register
    draw.line([(240, 115), (280, 115)], fill="#000000", width=1)
    draw.line([(280, 115), (280, 175)], fill="#000000", width=1)
    draw.text((245, 100), "Нет", fill="#000000", font=get_font(9))
    draw_rect((210, 175, 350, 225), "3", "Окно «Вход/\nРегистрация»")
    draw.line([(280, 225), (280, 255)], fill="#000000", width=1)
    draw_parall((210, 255, 350, 305), "4", "Ввод телефона\nи SMS кода")
    draw.line([(280, 305), (280, 335)], fill="#000000", width=1)
    draw_rhomb((210, 335, 350, 385), "5", "Вход успешен?")
    # Branch 5 No -> loop back to 3
    draw.line([(210, 360), (190, 360)], fill="#000000", width=1)
    draw.line([(190, 360), (190, 200)], fill="#000000", width=1)
    draw.line([(190, 200), (210, 200)], fill="#000000", width=1)
    draw.text((192, 345), "Нет", fill="#000000", font=get_font(9))
    # Branch 5 Yes -> to Map
    draw.line([(350, 360), (370, 360)], fill="#000000", width=1)
    draw.line([(370, 360), (370, 415)], fill="#000000", width=1)
    draw.line([(370, 415), (230, 415)], fill="#000000", width=1)
    draw.text((352, 345), "Да", fill="#000000", font=get_font(9))

    # Branch 2 Yes -> to Map
    draw.line([(150, 145), (150, 390)], fill="#000000", width=1)
    draw.text((155, 155), "Да", fill="#000000", font=get_font(9))

    # 6. Map Screen
    draw_rect((70, 390, 230, 440), "6", "Окно «Главная»\n(Карта и автопарк)")
    draw.line([(150, 440), (150, 470)], fill="#000000", width=1)

    # 7. Select car
    draw_parall((70, 470, 230, 520), "7", "Выбор авто\n(Маркер CarPin)")
    draw.line([(150, 520), (150, 550)], fill="#000000", width=1)

    # 8. Car details & tariff
    draw_rect((70, 550, 230, 600), "8", "Окно деталей авто\nи выбор тарифа")
    draw.line([(150, 600), (150, 630)], fill="#000000", width=1)

    # 9. Booking
    draw_rect((70, 630, 230, 675), "9", "Бронирование авто\n(Таймер 20 мин)")

    # Transition Col 1 -> Col 2 (NO ARROW)
    draw.line([(230, 655), (410, 655)], fill="#000000", width=1)
    draw.line([(410, 655), (410, 35)], fill="#000000", width=1)
    draw.line([(410, 35), (480, 35)], fill="#000000", width=1)

    # --- COLUMN 2: Inspection & Active Trip ---
    # 10. Inspection Check
    draw_rhomb((390, 35, 570, 95), "10", "Осмотр ТС:\nкузов в норме?")
    
    # Branch 10 No -> cancel & return to Map (NO ARROW)
    draw.line([(570, 65), (600, 65)], fill="#000000", width=1)
    draw.line([(600, 65), (600, 10)], fill="#000000", width=1)
    draw.line([(600, 10), (50, 10)], fill="#000000", width=1)
    draw.line([(50, 10), (50, 415)], fill="#000000", width=1)
    draw.line([(50, 415), (70, 415)], fill="#000000", width=1)
    draw.text((575, 50), "Нет", fill="#000000", font=get_font(9))

    # Branch 10 Yes -> Photo acceptance
    draw.line([(480, 95), (480, 130)], fill="#000000", width=1)
    draw.text((485, 105), "Да", fill="#000000", font=get_font(9))

    # 11. Photos
    draw_parall((400, 130, 560, 180), "11", "Фотоприемка\n4 ракурсов кузова")
    draw.line([(480, 180), (480, 215)], fill="#000000", width=1)

    # 12. Unlock
    draw_rect((400, 215, 560, 265), "12", "Открытие замков\nдверей авто")
    draw.line([(480, 265), (480, 300)], fill="#000000", width=1)

    # 13. Active trip
    draw_rect((400, 300, 560, 360), "13", "Окно «Поездка»:\nGPS трекинг (12с)\nи телеметрия")
    draw.line([(480, 360), (480, 400)], fill="#000000", width=1)

    # 14. Finish trip check
    draw_rhomb((390, 400, 570, 460), "14", "Завершить поездку\nна парковке?")
    
    # Branch 14 No -> loop back to 13
    draw.line([(570, 430), (590, 430)], fill="#000000", width=1)
    draw.line([(590, 430), (590, 330)], fill="#000000", width=1)
    draw.line([(590, 330), (560, 330)], fill="#000000", width=1)
    draw.text((572, 415), "Нет", fill="#000000", font=get_font(9))

    # Branch 14 Yes -> Lock doors
    draw.line([(480, 460), (480, 500)], fill="#000000", width=1)
    draw.text((485, 470), "Да", fill="#000000", font=get_font(9))

    # 15. Lock doors
    draw_rect((400, 500, 560, 550), "15", "Блокировка замков\nдверей авто")

    # Transition Col 2 -> Col 3 (NO ARROW)
    draw.line([(480, 550), (480, 600)], fill="#000000", width=1)
    draw.line([(480, 600), (710, 600)], fill="#000000", width=1)
    draw.line([(710, 600), (710, 60)], fill="#000000", width=1)
    draw.line([(710, 60), (810, 60)], fill="#000000", width=1)

    # --- COLUMN 3: Billing & Payment ---
    # 16. Generate bill
    draw_rect((730, 40, 890, 90), "16", "Генерация счета\n(Расчет стоимости)")
    draw.line([(810, 90), (810, 125)], fill="#000000", width=1)

    # 17. Promocode check
    draw_rhomb((720, 125, 900, 185), "17", "Введен валидный\nпромокод?")
    
    # Branch 17 Yes -> Discount
    draw.line([(810, 185), (810, 220)], fill="#000000", width=1)
    draw.text((815, 195), "Да", fill="#000000", font=get_font(9))
    draw_rect((730, 220, 890, 270), "18", "Пересчет суммы\nсо скидкой")
    draw.line([(810, 270), (810, 310)], fill="#000000", width=1)

    # Branch 17 No -> Bypass discount
    draw.line([(900, 155), (925, 155)], fill="#000000", width=1)
    draw.line([(925, 155), (925, 310)], fill="#000000", width=1)
    draw.line([(925, 310), (810, 310)], fill="#000000", width=1)
    draw.text((902, 140), "Нет", fill="#000000", font=get_font(9))

    # 19. Payment
    draw_parall((730, 310, 890, 360), "19", "Оплата счета\n(Карта / ЕРИП)")
    draw.line([(810, 360), (810, 400)], fill="#000000", width=1)

    # 20. Save history
    draw_rect((730, 400, 890, 455), "20", "Статус «Paid»,\nсохранение в историю")
    draw.line([(810, 455), (810, 500)], fill="#000000", width=1)

    # 21. End
    draw_oval((745, 500, 875, 535), "21", "Конец")

    out_path = os.path.join(ASSETS_DIR, "fig_2_1_algorithm.png")
    img.save(out_path)
    print(f"Generated Image 3 style flowchart at {out_path} ({W}x{H})")

if __name__ == "__main__":
    gen_algorithm_image3_style()

