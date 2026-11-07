import os
from PIL import Image, ImageDraw, ImageFont

ASSETS_DIR = r"d:\Carsharing\Mobile\doc_assets"
os.makedirs(ASSETS_DIR, exist_ok=True)

FONT_PATH = r"C:\Windows\Fonts\arial.ttf"
FONT_BOLD_PATH = r"C:\Windows\Fonts\arialbd.ttf"
if not os.path.exists(FONT_BOLD_PATH):
    FONT_BOLD_PATH = FONT_PATH

def get_font(size, bold=False):
    path = FONT_BOLD_PATH if bold else FONT_PATH
    try:
        return ImageFont.truetype(path, size)
    except:
        return ImageFont.load_default()

def draw_centered_text(draw, xy, text, font, fill, line_height=None):
    lines = str(text).split("\n")
    lh = line_height if line_height is not None else (font.size + 4 if hasattr(font, 'size') else 16)
    total_h = len(lines) * lh
    start_y = xy[1] - total_h // 2 + lh // 2
    for i, line in enumerate(lines):
        draw.text((xy[0], start_y + i * lh), line, font=font, fill=fill, anchor="mm")

def draw_phone_frame(draw, bbox, header_title="CarShare", status_time="14:30"):
    x1, y1, x2, y2 = bbox
    # Phone body
    draw.rounded_rectangle([x1, y1, x2, y2], radius=24, fill="#FFFFFF", outline="#1E293B", width=4)
    # Status bar
    draw.rounded_rectangle([x1, y1, x2, y1 + 32], radius=20, fill="#112347")
    draw.rectangle([x1, y1 + 20, x2, y1 + 32], fill="#112347")
    draw.text((x1 + 20, y1 + 8), status_time, fill="#FFFFFF", font=get_font(10, bold=True))
    draw.text((x2 - 55, y1 + 8), "LTE  95%", fill="#FFFFFF", font=get_font(10))
    # Header bar
    draw.rectangle([x1, y1 + 32, x2, y1 + 72], fill="#112347")
    draw.text((x1 + 18, y1 + 42), header_title, fill="#FFFFFF", font=get_font(14, bold=True))
    # Bottom home indicator
    draw.rounded_rectangle([(x1 + x2)//2 - 40, y2 - 12, (x1 + x2)//2 + 40, y2 - 6], radius=3, fill="#94A3B8")

# 1. FIG 1.1: ANYTIME BELARUS OVERVIEW
def gen_anytime():
    img = Image.new("RGB", (900, 520), "#F8FAFC")
    draw = ImageDraw.Draw(img)
    
    draw.text((30, 20), "Интерфейс мобильного приложения каршеринга «Anytime Беларусь»", fill="#0F172A", font=get_font(16, bold=True))
    
    # Screen 1: Map
    draw_phone_frame(draw, (40, 60, 300, 480), header_title="Anytime Беларусь", status_time="12:00")
    # Fake map background
    draw.rectangle([44, 134, 296, 460], fill="#E2E8F0")
    for gy in range(150, 450, 35):
        draw.line([(44, gy), (296, gy)], fill="#CBD5E1", width=1)
    for gx in range(60, 290, 40):
        draw.line([(gx, 134), (gx, 460)], fill="#CBD5E1", width=1)
    # Pins
    draw.ellipse([110, 210, 136, 236], fill="#E11D48")
    draw.text((123, 223), "P", fill="#FFFFFF", font=get_font(11, bold=True), anchor="mm")
    draw.ellipse([200, 280, 226, 306], fill="#E11D48")
    draw.text((213, 293), "P", fill="#FFFFFF", font=get_font(11, bold=True), anchor="mm")
    # Selected car bottom sheet
    draw.rounded_rectangle([52, 340, 288, 455], radius=12, fill="#FFFFFF", outline="#E2E8F0", width=1)
    draw.text((64, 350), "Volkswagen Polo", fill="#0F172A", font=get_font(12, bold=True))
    draw.text((64, 368), "0.41 BYN/мин • Топливо 78%", fill="#64748B", font=get_font(10))
    draw.rounded_rectangle([64, 395, 276, 435], radius=6, fill="#E11D48")
    draw.text((170, 415), "Забронировать (20 мин)", fill="#FFFFFF", font=get_font(11, bold=True), anchor="mm")
    
    # Screen 2: Booking Active
    draw_phone_frame(draw, (330, 60, 590, 480), header_title="Бронь: VW Polo", status_time="12:05")
    draw.rectangle([334, 134, 586, 460], fill="#FFFFFF")
    draw.rounded_rectangle([350, 150, 570, 250], radius=10, fill="#FFF1F2", outline="#FECDD3", width=1)
    draw.text((460, 180), "17:42", fill="#E11D48", font=get_font(28, bold=True), anchor="mm")
    draw.text((460, 215), "Бесплатное время ожидания", fill="#881337", font=get_font(11), anchor="mm")
    draw.text((350, 275), "Адрес: пр-т Независимости, 4", fill="#334155", font=get_font(11))
    draw.text((350, 295), "Госномер: 7TAX 1234", fill="#334155", font=get_font(11))
    draw.rounded_rectangle([350, 330, 570, 370], radius=6, fill="#2563EB")
    draw.text((460, 350), "Помигать / Посигналить", fill="#FFFFFF", font=get_font(11, bold=True), anchor="mm")
    draw.rounded_rectangle([350, 385, 570, 425], radius=6, fill="#16A34A")
    draw.text((460, 405), "Начать осмотр и аренду", fill="#FFFFFF", font=get_font(11, bold=True), anchor="mm")
    
    # Feature list card
    draw.rounded_rectangle([620, 80, 880, 460], radius=10, fill="#FFFFFF", outline="#CBD5E1", width=2)
    draw.text((635, 95), "Характеристики сервиса:", fill="#0F172A", font=get_font(13, bold=True))
    features = [
        "• Крупнейший парк в РБ (Polo, Coolray)",
        "• Поминутные и суточные тарифы",
        "• 20 минут бесплатной брони",
        "• Авторизация по номеру +375",
        "• Оплата привязанной картой",
        "Недостатки:",
        "- Задержки GPS при слабой связи",
        "- Нет прямой интеграции с ЕРИП",
        "- Закрытый API без экосистемы"
    ]
    cy = 130
    for f in features:
        color = "#DC2626" if f.startswith("-") else ("#0F172A" if not f.startswith("Нед") else "#B91C1C")
        bold = True if f.startswith("Нед") else False
        draw.text((635, cy), f, fill=color, font=get_font(11, bold=bold))
        cy += 24
        
    img.save(os.path.join(ASSETS_DIR, "fig_1_1_anytime.png"))
    print("Generated fig_1_1_anytime.png")

# 2. FIG 1.2: YANDEX DRIVE OVERVIEW
def gen_yandex():
    img = Image.new("RGB", (900, 520), "#F8FAFC")
    draw = ImageDraw.Draw(img)
    
    draw.text((30, 20), "Интерфейс мобильного приложения каршеринга «Яндекс Драйв»", fill="#0F172A", font=get_font(16, bold=True))
    
    # Screen 1
    draw_phone_frame(draw, (40, 60, 300, 480), header_title="Яндекс Драйв", status_time="15:10")
    draw.rectangle([44, 134, 296, 460], fill="#F1F5F9")
    # Radar circle
    draw.ellipse([80, 180, 260, 360], outline="#CBD5E1", width=2)
    draw.ellipse([120, 220, 220, 320], outline="#94A3B8", width=1)
    draw.ellipse([160, 260, 180, 280], fill="#3B82F6")
    # Floating cards
    draw.rounded_rectangle([55, 330, 285, 445], radius=10, fill="#FFFFFF", outline="#E2E8F0", width=1)
    draw.text((65, 342), "Тариф «Фикс»", fill="#0F172A", font=get_font(12, bold=True))
    draw.text((65, 362), "Цена известна заранее до поездки", fill="#64748B", font=get_font(10))
    draw.text((65, 385), "Тариф «Минуты»: 0.38 - 0.65 руб", fill="#2563EB", font=get_font(10, bold=True))
    draw.rounded_rectangle([65, 405, 275, 435], radius=6, fill="#FACC15")
    draw.text((170, 420), "Выбрать маршрут", fill="#000000", font=get_font(11, bold=True), anchor="mm")
    
    # Screen 2
    draw_phone_frame(draw, (330, 60, 590, 480), header_title="Драйв: В пути", status_time="15:22")
    draw.rectangle([334, 134, 586, 460], fill="#1E293B")
    draw.text((460, 160), "Скорость: 54 км/ч", fill="#38BDF8", font=get_font(16, bold=True), anchor="mm")
    draw.rounded_rectangle([350, 190, 570, 320], radius=10, fill="#334155")
    draw.text((365, 205), "Оценка вождения: 96 / 100", fill="#4ADE80", font=get_font(12, bold=True))
    draw.text((365, 230), "Пройдено: 8.4 км", fill="#F8FAFC", font=get_font(11))
    draw.text((365, 255), "Время в пути: 14 мин", fill="#F8FAFC", font=get_font(11))
    draw.text((365, 280), "Текущая сумма: 7.20 руб", fill="#FACC15", font=get_font(13, bold=True))
    draw.rounded_rectangle([350, 370, 570, 420], radius=8, fill="#EF4444")
    draw.text((460, 395), "Завершить поездку", fill="#FFFFFF", font=get_font(12, bold=True), anchor="mm")
    
    # Comparison Notes
    draw.rounded_rectangle([620, 80, 880, 460], radius=10, fill="#FFFFFF", outline="#CBD5E1", width=2)
    draw.text((635, 95), "Особенности Я.Драйв:", fill="#0F172A", font=get_font(13, bold=True))
    features = [
        "• Динамическое ценообразование",
        "• Пакетные тарифы «Часы и дни»",
        "• Телематика и оценка стиля",
        "• Интеграция с Яндекс Go",
        "Недостатки:",
        "- Непрозрачный расчет цены",
        "- Высокая ресурсоемкость",
        "- Зависимость от сервисов Яндекса",
        "- Ограниченная доступность в РБ"
    ]
    cy = 130
    for f in features:
        color = "#DC2626" if f.startswith("-") else ("#0F172A" if not f.startswith("Нед") else "#B91C1C")
        bold = True if f.startswith("Нед") else False
        draw.text((635, cy), f, fill=color, font=get_font(11, bold=bold))
        cy += 24
        
    img.save(os.path.join(ASSETS_DIR, "fig_1_2_yandex.png"))
    print("Generated fig_1_2_yandex.png")

# 3. FIG 1.3: CITYDRIVE OVERVIEW
def gen_citydrive():
    img = Image.new("RGB", (900, 520), "#F8FAFC")
    draw = ImageDraw.Draw(img)
    
    draw.text((30, 20), "Интерфейс мобильного приложения каршеринга «Ситидрайв»", fill="#0F172A", font=get_font(16, bold=True))
    
    draw_phone_frame(draw, (40, 60, 300, 480), header_title="Ситидрайв", status_time="10:15")
    draw.rectangle([44, 134, 296, 460], fill="#FFFFFF")
    draw.rounded_rectangle([55, 150, 285, 230], radius=10, fill="#F0FDF4", outline="#BBF7D0", width=1)
    draw.text((65, 162), "Программа лояльности", fill="#166534", font=get_font(12, bold=True))
    draw.text((65, 185), "Уровень: Любитель (Кэшбэк 6%)", fill="#15803D", font=get_font(10))
    draw.text((65, 205), "Баланс: 420 бонусов", fill="#15803D", font=get_font(11, bold=True))
    
    draw.rounded_rectangle([55, 250, 285, 430], radius=10, fill="#FFFFFF", outline="#E2E8F0", width=1)
    draw.text((65, 265), "Пакетные абонементы", fill="#0F172A", font=get_font(12, bold=True))
    draw.text((65, 290), "• 2 часа + 20 км: 25 BYN", fill="#334155", font=get_font(10))
    draw.text((65, 315), "• 6 часов + 50 км: 55 BYN", fill="#334155", font=get_font(10))
    draw.text((65, 340), "• Сутки + 100 км: 85 BYN", fill="#334155", font=get_font(10))
    draw.rounded_rectangle([65, 380, 275, 415], radius=6, fill="#16A34A")
    draw.text((170, 397), "Купить абонемент", fill="#FFFFFF", font=get_font(11, bold=True), anchor="mm")
    
    # Comparison Notes
    draw.rounded_rectangle([340, 80, 880, 460], radius=10, fill="#FFFFFF", outline="#CBD5E1", width=2)
    draw.text((360, 100), "Сравнительный анализ аналогов и обоснование проекта «CarShare»", fill="#0F172A", font=get_font(14, bold=True))
    
    table_data = [
        ("Критерий / Сервис", "Anytime РБ", "Яндекс Драйв", "Разрабатываемый CarShare"),
        ("Платформа", "Kotlin / Swift", "React / Native", ".NET MAUI (.NET 9) C#"),
        ("Тарифные планы", "Минуты / Сутки", "Динамический / Фикс", "Минуты / Км / Сутки"),
        ("Оплата через ЕРИП", "Нет (только карта)", "Нет (Яндекс Pay)", "Да (ЕРИП + Банковские карты)"),
        ("Верификация прав", "Ручная оператором", "AI-распознавание", "Пошаговая с фотоконтролем"),
        ("Открытость API", "Закрытый сервис", "Закрытая экосистема", "Модульная архитектура REST"),
        ("Отказоустойчивость", "Требует онлайн", "Требует онлайн", "Локальный кэш + оффлайн-буфер")
    ]
    
    cy = 140
    for row in table_data:
        is_h = (row == table_data[0])
        bg = "#F1F5F9" if is_h else "#FFFFFF"
        draw.rectangle([350, cy, 870, cy + 32], fill=bg, outline="#E2E8F0")
        f = get_font(10, bold=is_h)
        draw.text((360, cy + 8), row[0], fill="#0F172A", font=f)
        draw.text((540, cy + 8), row[1], fill="#475569", font=f)
        draw.text((660, cy + 8), row[2], fill="#475569", font=f)
        draw.text((760, cy + 8), row[3], fill="#1E40AF" if not is_h else "#0F172A", font=get_font(10, bold=True if not is_h else True))
        cy += 34
        
    img.save(os.path.join(ASSETS_DIR, "fig_1_3_citydrive.png"))
    print("Generated fig_1_3_citydrive.png")

# 4. FIG 5.1: AUTH & 4-STEP REGISTRATION
def gen_auth_flow():
    img = Image.new("RGB", (1000, 520), "#F8FAFC")
    draw = ImageDraw.Draw(img)
    
    draw.text((30, 20), "Интерфейс авторизации и 4-х шаговой регистрации (RegistrationViewModel)", fill="#0F172A", font=get_font(16, bold=True))
    
    # Step 1: Phone + SMS
    draw_phone_frame(draw, (30, 60, 250, 480), header_title="Шаг 1: Телефон", status_time="14:00")
    draw.rectangle([34, 134, 246, 460], fill="#FFFFFF")
    draw.text((45, 150), "Вход / Регистрация", fill="#0F172A", font=get_font(12, bold=True))
    draw.text((45, 175), "Номер телефона (+375):", fill="#475569", font=get_font(10))
    draw.rounded_rectangle([45, 195, 235, 230], radius=6, fill="#F8FAFC", outline="#CBD5E1")
    draw.text((55, 206), "+375 (29) 123-45-67", fill="#0F172A", font=get_font(10))
    draw.text((45, 245), "Код из SMS:", fill="#475569", font=get_font(10))
    draw.rounded_rectangle([45, 265, 235, 300], radius=6, fill="#F8FAFC", outline="#CBD5E1")
    draw.text((55, 276), "4 8 2 9", fill="#0F172A", font=get_font(12, bold=True))
    draw.rounded_rectangle([45, 320, 235, 355], radius=6, fill="#1E88E5")
    draw.text((140, 337), "Подтвердить код", fill="#FFFFFF", font=get_font(10, bold=True), anchor="mm")
    
    # Step 2: Personal Info
    draw_phone_frame(draw, (270, 60, 490, 480), header_title="Шаг 2: Данные", status_time="14:02")
    draw.rectangle([274, 134, 486, 460], fill="#FFFFFF")
    draw.text((285, 150), "Личные данные", fill="#0F172A", font=get_font(12, bold=True))
    draw.text((285, 175), "Имя:", fill="#475569", font=get_font(10))
    draw.rounded_rectangle([285, 195, 475, 225], radius=6, fill="#F8FAFC", outline="#CBD5E1")
    draw.text((295, 205), "Михаил", fill="#0F172A", font=get_font(10))
    draw.text((285, 235), "Фамилия:", fill="#475569", font=get_font(10))
    draw.rounded_rectangle([285, 255, 475, 285], radius=6, fill="#F8FAFC", outline="#CBD5E1")
    draw.text((295, 265), "Колупаев", fill="#0F172A", font=get_font(10))
    draw.text((285, 295), "Email:", fill="#475569", font=get_font(10))
    draw.rounded_rectangle([285, 315, 475, 345], radius=6, fill="#F8FAFC", outline="#CBD5E1")
    draw.text((295, 325), "m.kolupaev@mail.ru", fill="#0F172A", font=get_font(10))
    draw.rounded_rectangle([285, 370, 475, 405], radius=6, fill="#1E88E5")
    draw.text((380, 387), "Далее (к документам)", fill="#FFFFFF", font=get_font(10, bold=True), anchor="mm")
    
    # Step 3: Driver License
    draw_phone_frame(draw, (510, 60, 730, 480), header_title="Шаг 3: ВУ", status_time="14:04")
    draw.rectangle([514, 134, 726, 460], fill="#FFFFFF")
    draw.text((525, 150), "Водительское удостоверение", fill="#0F172A", font=get_font(11, bold=True))
    draw.text((525, 175), "Серия и номер ВУ:", fill="#475569", font=get_font(10))
    draw.rounded_rectangle([525, 195, 715, 225], radius=6, fill="#F8FAFC", outline="#CBD5E1")
    draw.text((535, 205), "AA 1234567", fill="#0F172A", font=get_font(10))
    draw.text((525, 235), "Категория:", fill="#475569", font=get_font(10))
    draw.rounded_rectangle([525, 255, 715, 285], radius=6, fill="#F8FAFC", outline="#CBD5E1")
    draw.text((535, 265), "B (Легковые авто)", fill="#0F172A", font=get_font(10))
    draw.text((525, 295), "Фото документа:", fill="#475569", font=get_font(10))
    draw.rounded_rectangle([525, 315, 715, 365], radius=6, fill="#EFF6FF", outline="#93C5FD")
    draw.text((620, 340), "license_photo.jpg (Загружено)", fill="#1E40AF", font=get_font(9, bold=True), anchor="mm")
    draw.rounded_rectangle([525, 385, 715, 420], radius=6, fill="#1E88E5")
    draw.text((620, 402), "Завершить регистрацию", fill="#FFFFFF", font=get_font(10, bold=True), anchor="mm")
    
    # Step 4: Success
    draw_phone_frame(draw, (750, 60, 970, 480), header_title="Готово!", status_time="14:05")
    draw.rectangle([754, 134, 966, 460], fill="#FFFFFF")
    draw.ellipse([830, 180, 890, 240], fill="#DCFCE7", outline="#22C55E", width=2)
    draw.text((860, 210), "OK", fill="#15803D", font=get_font(16, bold=True), anchor="mm")
    draw.text((860, 260), "Регистрация завершена!", fill="#0F172A", font=get_font(11, bold=True), anchor="mm")
    draw.text((860, 285), "Документы отправлены\nна верификацию.", fill="#64748B", font=get_font(10), anchor="mm")
    draw.rounded_rectangle([765, 330, 955, 365], radius=6, fill="#16A34A")
    draw.text((860, 347), "Перейти к карте", fill="#FFFFFF", font=get_font(10, bold=True), anchor="mm")
    
    img.save(os.path.join(ASSETS_DIR, "fig_5_1_auth_flow.png"))
    print("Generated fig_5_1_auth_flow.png")

# 5. FIG 5.2: MAIN MAP SCREEN
def gen_main_map():
    img = Image.new("RGB", (500, 680), "#F8FAFC")
    draw = ImageDraw.Draw(img)
    
    draw_phone_frame(draw, (50, 20, 450, 660), header_title="CarShare — Поиск авто", status_time="14:30")
    # Map area
    draw.rectangle([54, 94, 446, 636], fill="#E2E8F0")
    
    # Streets grid
    for y in [150, 250, 380, 500]:
        draw.line([(54, y), (446, y)], fill="#CBD5E1", width=6)
    for x in [120, 220, 340]:
        draw.line([(x, 94), (x, 636)], fill="#CBD5E1", width=6)
        
    # User location pin
    draw.ellipse([210, 370, 230, 390], fill="#2563EB", outline="#FFFFFF", width=2)
    
    # Car pins
    def draw_car_pin(x, y, model, price):
        draw.rounded_rectangle([x - 45, y - 35, x + 45, y - 10], radius=6, fill="#112347")
        draw.text((x, y - 23), f"{model} {price}", fill="#FFFFFF", font=get_font(9, bold=True), anchor="mm")
        draw.polygon([(x, y), (x - 6, y - 10), (x + 6, y - 10)], fill="#112347")
        draw.ellipse([x - 12, y - 30, x + 12, y - 6], fill="#22C55E", outline="#FFFFFF", width=1)
        
    draw_car_pin(150, 220, "Audi A4", "0.45")
    draw_car_pin(310, 180, "VW Polo", "0.36")
    draw_car_pin(260, 470, "Tesla 3", "0.62")
    draw_car_pin(120, 520, "Kia Sportage", "0.48")
    
    # Search & Filter bar top
    draw.rounded_rectangle([70, 105, 430, 145], radius=8, fill="#FFFFFF", outline="#CBD5E1", width=1)
    draw.text((85, 118), "Поиск по модели, классу, топливу...", fill="#94A3B8", font=get_font(10))
    
    # Quick filter chips
    chips = ["Все (18)", "Эконом", "Комфорт", "Электро"]
    cx = 70
    for i, c in enumerate(chips):
        bg = "#112347" if i == 0 else "#FFFFFF"
        tc = "#FFFFFF" if i == 0 else "#334155"
        draw.rounded_rectangle([cx, 155, cx + 75, 180], radius=12, fill=bg, outline="#CBD5E1")
        draw.text((cx + 37, 167), c, fill=tc, font=get_font(9, bold=True), anchor="mm")
        cx += 85
        
    # Selected Car Bottom Sheet Card
    draw.rounded_rectangle([65, 470, 435, 625], radius=14, fill="#FFFFFF", outline="#CBD5E1", width=2)
    draw.text((80, 485), "Audi A4 Quattro (2023)", fill="#0F172A", font=get_font(13, bold=True))
    draw.text((80, 505), "7TAX 8891 • 2.0 TFSI • АКПП", fill="#64748B", font=get_font(10))
    draw.text((80, 525), "Топливо: 85% • Расстояние: 250 м (3 мин)", fill="#2563EB", font=get_font(10))
    
    draw.rounded_rectangle([80, 550, 420, 595], radius=8, fill="#112347")
    draw.text((250, 572), "Выбрать тариф и забронировать", fill="#FFFFFF", font=get_font(11, bold=True), anchor="mm")
    
    img.save(os.path.join(ASSETS_DIR, "fig_5_2_main_map.png"))
    print("Generated fig_5_2_main_map.png")

# 6. FIG 5.3: CAR DETAILS & TARIFF SELECTOR
def gen_car_details():
    img = Image.new("RGB", (500, 680), "#F8FAFC")
    draw = ImageDraw.Draw(img)
    
    draw_phone_frame(draw, (50, 20, 450, 660), header_title="Audi A4 — Детали", status_time="14:32")
    draw.rectangle([54, 94, 446, 636], fill="#FFFFFF")
    
    # Car image placeholder
    draw.rectangle([54, 94, 446, 260], fill="#F1F5F9")
    draw.rounded_rectangle([100, 130, 400, 230], radius=10, fill="#E2E8F0")
    draw.text((250, 180), "[ Фото автомобиля Audi A4 ]", fill="#64748B", font=get_font(12, bold=True), anchor="mm")
    
    # Specs
    draw.text((70, 275), "Характеристики автомобиля", fill="#0F172A", font=get_font(13, bold=True))
    specs = [
        ("Коробка:", "Автоматическая (АКПП)"),
        ("Топливо:", "АИ-95 (Бензин, бак 85%)"),
        ("Двигатель:", "2.0 л, 190 л.с."),
        ("Мест:", "5 мест, кожаный салон")
    ]
    sy = 300
    for k, v in specs:
        draw.text((70, sy), k, fill="#64748B", font=get_font(10))
        draw.text((160, sy), v, fill="#0F172A", font=get_font(10, bold=True))
        sy += 20
        
    # Tariff Selection Section
    draw.text((70, 390), "Выберите тарифный план:", fill="#0F172A", font=get_font(13, bold=True))
    
    # 3 Tariffs
    tariffs = [
        ("Поминутный", "0.45 BYN / мин", "Идеально для коротких поездок", True),
        ("Покилометровый", "0.85 BYN / км", "Для свободных загородных дорог", False),
        ("Посуточный", "89.00 BYN / сутки", "Включено 100 км пробега", False)
    ]
    ty = 415
    for title, price, desc, sel in tariffs:
        border = "#2563EB" if sel else "#E2E8F0"
        bg = "#EFF6FF" if sel else "#FFFFFF"
        draw.rounded_rectangle([70, ty, 430, ty + 50], radius=8, fill=bg, outline=border, width=2 if sel else 1)
        draw.text((85, ty + 10), title, fill="#0F172A", font=get_font(11, bold=True))
        draw.text((85, ty + 28), desc, fill="#64748B", font=get_font(9))
        draw.text((415, ty + 18), price, fill="#1D4ED8" if sel else "#0F172A", font=get_font(11, bold=True), anchor="rm")
        ty += 58
        
    # Confirm Booking Button
    draw.rounded_rectangle([70, 595, 430, 635], radius=8, fill="#16A34A")
    draw.text((250, 615), "Подтвердить бронирование", fill="#FFFFFF", font=get_font(12, bold=True), anchor="mm")
    
    img.save(os.path.join(ASSETS_DIR, "fig_5_3_car_details.png"))
    print("Generated fig_5_3_car_details.png")

# 7. FIG 5.4: BOOKING ACTIVE & FIG 5.5 ACCEPTANCE
def gen_booking_and_trip():
    # 5.4 Booking
    img1 = Image.new("RGB", (500, 680), "#F8FAFC")
    draw1 = ImageDraw.Draw(img1)
    draw_phone_frame(draw1, (50, 20, 450, 660), header_title="Бронь активна", status_time="14:35")
    draw1.rectangle([54, 94, 446, 636], fill="#FFFFFF")
    
    draw1.rounded_rectangle([70, 120, 430, 260], radius=12, fill="#FFFBEB", outline="#FCD34D", width=2)
    draw1.text((250, 150), "19:45", fill="#D97706", font=get_font(36, bold=True), anchor="mm")
    draw1.text((250, 195), "Бесплатное бронирование", fill="#92400E", font=get_font(12, bold=True), anchor="mm")
    draw1.text((250, 225), "Автомобиль ожидает вас по адресу:\nул. Немига, д. 5 (220 метров)", fill="#78350F", font=get_font(10), anchor="mm")
    
    draw1.rounded_rectangle([70, 280, 430, 420], radius=10, fill="#F8FAFC", outline="#E2E8F0")
    draw1.text((85, 295), "Audi A4 • 7TAX 8891", fill="#0F172A", font=get_font(12, bold=True))
    draw1.text((85, 320), "Тариф: Поминутный (0.45 BYN/мин)", fill="#64748B", font=get_font(10))
    draw1.text((85, 345), "Топливо: 85% (Бензин АИ-95)", fill="#64748B", font=get_font(10))
    draw1.text((85, 370), "После 20 минут включится платный режим", fill="#DC2626", font=get_font(10))
    
    draw1.rounded_rectangle([70, 450, 430, 495], radius=8, fill="#2563EB")
    draw1.text((250, 472), "Помигать фарами (Найти авто)", fill="#FFFFFF", font=get_font(11, bold=True), anchor="mm")
    
    draw1.rounded_rectangle([70, 510, 430, 555], radius=8, fill="#16A34A")
    draw1.text((250, 532), "Начать осмотр автомобиля", fill="#FFFFFF", font=get_font(11, bold=True), anchor="mm")
    
    draw1.rounded_rectangle([70, 570, 430, 615], radius=8, fill="#EF4444")
    draw1.text((250, 592), "Отменить бронирование", fill="#FFFFFF", font=get_font(11, bold=True), anchor="mm")
    
    img1.save(os.path.join(ASSETS_DIR, "fig_5_4_booking.png"))
    print("Generated fig_5_4_booking.png")

    # 5.6 Current Trip
    img2 = Image.new("RGB", (500, 680), "#F8FAFC")
    draw2 = ImageDraw.Draw(img2)
    draw_phone_frame(draw2, (50, 20, 450, 660), header_title="Активная поездка", status_time="14:52")
    draw2.rectangle([54, 94, 446, 636], fill="#0F172A")
    
    draw2.text((250, 130), "Audi A4 (7TAX 8891)", fill="#94A3B8", font=get_font(12), anchor="mm")
    draw2.text((250, 185), "11.25 BYN", fill="#FACC15", font=get_font(38, bold=True), anchor="mm")
    draw2.text((250, 225), "Текущая стоимость поездки", fill="#64748B", font=get_font(10), anchor="mm")
    
    # Telemetry dashboard
    draw2.rounded_rectangle([70, 255, 430, 390], radius=12, fill="#1E293B", outline="#334155")
    metrics = [
        ("Время в пути", "25 мин", "Пройдено", "14.2 км"),
        ("Текущая скорость", "52 км/ч", "Тариф", "0.45 BYN/мин"),
        ("GPS Трекинг", "Активен (12с)", "Топливо", "81%")
    ]
    my = 275
    for l1, v1, l2, v2 in metrics:
        draw2.text((90, my), l1, fill="#94A3B8", font=get_font(9))
        draw2.text((90, my + 15), v1, fill="#FFFFFF", font=get_font(11, bold=True))
        draw2.text((270, my), l2, fill="#94A3B8", font=get_font(9))
        draw2.text((270, my + 15), v2, fill="#38BDF8", font=get_font(11, bold=True))
        my += 40
        
    draw2.rounded_rectangle([70, 410, 430, 470], radius=8, fill="#1E293B", outline="#334155")
    draw2.text((85, 425), "Геопозиция: пр-т Победителей, 59", fill="#F8FAFC", font=get_font(10))
    draw2.text((85, 445), "Координаты: 53.9167° N, 27.5312° E", fill="#64748B", font=get_font(9))
    
    draw2.rounded_rectangle([70, 490, 430, 535], radius=8, fill="#D97706")
    draw2.text((250, 512), "Режим «Ожидание» (0.15 BYN/мин)", fill="#FFFFFF", font=get_font(11, bold=True), anchor="mm")
    
    draw2.rounded_rectangle([70, 555, 430, 605], radius=8, fill="#DC2626")
    draw2.text((250, 580), "Завершить поездку", fill="#FFFFFF", font=get_font(13, bold=True), anchor="mm")
    
    img2.save(os.path.join(ASSETS_DIR, "fig_5_6_current_trip.png"))
    print("Generated fig_5_6_current_trip.png")

# 8. FIG 5.7: BILLING & PAYMENT & FIG 5.8: PROFILE
def gen_billing_profile():
    # 5.7 Billing
    img1 = Image.new("RGB", (500, 680), "#F8FAFC")
    draw1 = ImageDraw.Draw(img1)
    draw_phone_frame(draw1, (50, 20, 450, 660), header_title="Счет #1042", status_time="15:05")
    draw1.rectangle([54, 94, 446, 636], fill="#FFFFFF")
    
    draw1.text((70, 115), "Детализация счета", fill="#0F172A", font=get_font(14, bold=True))
    draw1.text((70, 138), "Поездка: Audi A4 • 14.2 км • 25 мин", fill="#64748B", font=get_font(10))
    
    bill_lines = [
        ("Аренда по тарифу (25 мин)", "11.25 BYN"),
        ("Пробег (14.2 км)", "Включен"),
        ("Скидка по промокоду (WELCOME10)", "-1.12 BYN"),
        ("Итого к оплате:", "10.13 BYN")
    ]
    by = 175
    for l, val in bill_lines:
        is_total = (l.startswith("Итого"))
        f = get_font(11, bold=is_total)
        draw1.text((70, by), l, fill="#0F172A" if is_total else "#475569", font=f)
        draw1.text((430, by), val, fill="#1E40AF" if is_total else "#0F172A", font=get_font(12 if is_total else 11, bold=is_total), anchor="rm")
        by += 28
        
    draw1.text((70, 310), "Способ оплаты:", fill="#0F172A", font=get_font(13, bold=True))
    methods = [
        ("Банковская карта (Visa •••• 4512)", True),
        ("Система «Расчет» (ЕРИП)", False),
        ("Бонусный счет (Баланс: 5.00 BYN)", False)
    ]
    my = 335
    for m, sel in methods:
        border = "#2563EB" if sel else "#E2E8F0"
        bg = "#EFF6FF" if sel else "#FFFFFF"
        draw1.rounded_rectangle([70, my, 430, my + 42], radius=8, fill=bg, outline=border, width=2 if sel else 1)
        draw1.text((85, my + 14), m, fill="#0F172A", font=get_font(10, bold=sel))
        my += 50
        
    # Promo code field
    draw1.rounded_rectangle([70, 495, 320, 535], radius=6, fill="#F8FAFC", outline="#CBD5E1")
    draw1.text((85, 510), "WELCOME10", fill="#166534", font=get_font(10, bold=True))
    draw1.rounded_rectangle([330, 495, 430, 535], radius=6, fill="#334155")
    draw1.text((380, 515), "Применен", fill="#FFFFFF", font=get_font(9, bold=True), anchor="mm")
    
    # Pay Button
    draw1.rounded_rectangle([70, 570, 430, 615], radius=8, fill="#16A34A")
    draw1.text((250, 592), "Оплатить 10.13 BYN", fill="#FFFFFF", font=get_font(13, bold=True), anchor="mm")
    
    img1.save(os.path.join(ASSETS_DIR, "fig_5_7_billing.png"))
    print("Generated fig_5_7_billing.png")

    # 5.8 Profile & Documents
    img2 = Image.new("RGB", (500, 680), "#F8FAFC")
    draw2 = ImageDraw.Draw(img2)
    draw_phone_frame(draw2, (50, 20, 450, 660), header_title="Профиль и Документы", status_time="15:15")
    draw2.rectangle([54, 94, 446, 636], fill="#FFFFFF")
    
    # Avatar & Info
    draw2.ellipse([210, 115, 290, 195], fill="#112347")
    draw2.text((250, 155), "МК", fill="#FFFFFF", font=get_font(24, bold=True), anchor="mm")
    draw2.text((250, 215), "Михаил Колупаев", fill="#0F172A", font=get_font(14, bold=True), anchor="mm")
    draw2.text((250, 235), "+375 (29) 123-45-67 • Рейтинг: 4.95", fill="#64748B", font=get_font(10), anchor="mm")
    
    # Verification Badge
    draw2.rounded_rectangle([150, 255, 350, 285], radius=15, fill="#DCFCE7", outline="#22C55E")
    draw2.text((250, 270), "Профиль верифицирован", fill="#15803D", font=get_font(10, bold=True), anchor="mm")
    
    # Documents Section
    draw2.text((70, 310), "Загруженные документы:", fill="#0F172A", font=get_font(12, bold=True))
    draw2.rounded_rectangle([70, 330, 430, 410], radius=8, fill="#F8FAFC", outline="#E2E8F0")
    draw2.text((85, 345), "Водительское удостоверение", fill="#0F172A", font=get_font(11, bold=True))
    draw2.text((85, 365), "Серия: AA 1234567 • Категория: B", fill="#64748B", font=get_font(10))
    draw2.text((85, 385), "Срок действия: до 15.08.2032 • Статус: Одобрено", fill="#16A34A", font=get_font(10, bold=True))
    
    # Menu items
    items = [
        "История совершенных поездок",
        "Мои счета и квитанции",
        "Привязанные банковские карты",
        "Правила сервиса и поддержка"
    ]
    iy = 430
    for it in items:
        draw2.rounded_rectangle([70, iy, 430, iy + 38], radius=6, fill="#FFFFFF", outline="#E2E8F0")
        draw2.text((85, iy + 12), it, fill="#334155", font=get_font(10, bold=True))
        draw2.text((415, iy + 12), ">", fill="#94A3B8", font=get_font(11, bold=True), anchor="rm")
        iy += 45
        
    img2.save(os.path.join(ASSETS_DIR, "fig_5_8_profile_docs.png"))
    print("Generated fig_5_8_profile_docs.png")

# 9. FIG 5.5 ACCEPTANCE & FIG 5.9 TRIP HISTORY & FIG 5.10 LOGOUT
def gen_remaining_screens():
    # 5.5 Acceptance
    img1 = Image.new("RGB", (500, 680), "#F8FAFC")
    draw1 = ImageDraw.Draw(img1)
    draw_phone_frame(draw1, (50, 20, 450, 660), header_title="Осмотр авто", status_time="14:40")
    draw1.rectangle([54, 94, 446, 636], fill="#FFFFFF")
    draw1.text((70, 115), "Фиксация состояния авто", fill="#0F172A", font=get_font(13, bold=True))
    draw1.text((70, 138), "Сделайте фото видимых повреждений (кузов, салон)", fill="#64748B", font=get_font(10))
    
    # 4 photo boxes
    boxes = [
        (70, 165, 240, 265, "Спереди слева", True),
        (260, 165, 430, 265, "Сзади справа", True),
        (70, 280, 240, 380, "Лобовое стекло", False),
        (260, 280, 430, 380, "Салон / панель", False)
    ]
    for x1, y1, x2, y2, title, done in boxes:
        bg = "#DCFCE7" if done else "#F8FAFC"
        border = "#22C55E" if done else "#CBD5E1"
        draw1.rounded_rectangle([x1, y1, x2, y2], radius=8, fill=bg, outline=border, width=1)
        draw1.text(((x1+x2)//2, y1 + 35), "[ + Фото ]" if not done else "[ Фото OK ]", fill="#15803D" if done else "#94A3B8", font=get_font(11, bold=True), anchor="mm")
        draw1.text(((x1+x2)//2, y1 + 65), title, fill="#0F172A", font=get_font(9), anchor="mm")
        
    draw1.rounded_rectangle([70, 400, 430, 480], radius=8, fill="#F8FAFC", outline="#CBD5E1")
    draw1.text((85, 415), "Комментарий к повреждениям:", fill="#475569", font=get_font(10))
    draw1.text((85, 440), "Небольшая царапина на заднем правом крыле", fill="#0F172A", font=get_font(10))
    
    draw1.rounded_rectangle([70, 500, 430, 545], radius=8, fill="#112347")
    draw1.text((250, 522), "Открыть замки дверей", fill="#FFFFFF", font=get_font(11, bold=True), anchor="mm")
    
    draw1.rounded_rectangle([70, 560, 430, 605], radius=8, fill="#16A34A")
    draw1.text((250, 582), "Начать поездку", fill="#FFFFFF", font=get_font(12, bold=True), anchor="mm")
    
    img1.save(os.path.join(ASSETS_DIR, "fig_5_5_acceptance.png"))
    print("Generated fig_5_5_acceptance.png")

    # 5.9 Trip History
    img2 = Image.new("RGB", (500, 680), "#F8FAFC")
    draw2 = ImageDraw.Draw(img2)
    draw_phone_frame(draw2, (50, 20, 450, 660), header_title="История поездок", status_time="15:30")
    draw2.rectangle([54, 94, 446, 636], fill="#FFFFFF")
    draw2.text((70, 115), "Завершенные поездки (Всего: 14)", fill="#0F172A", font=get_font(13, bold=True))
    
    trips = [
        ("Audi A4 Quattro", "Сегодня, 14:27 - 14:52 (25 мин)", "14.2 км • 10.13 BYN", "Пр-т Независимости -> Победителей"),
        ("Volkswagen Polo", "Вчера, 18:10 - 18:32 (22 мин)", "9.5 км • 7.92 BYN", "Ул. Немига -> Ул. Я. Коласа"),
        ("Tesla Model 3", "28 Октября, 11:05 - 12:45 (1ч 40м)", "42.0 км • 35.50 BYN", "Минск -> Аэропорт Минск-2"),
        ("Kia Sportage", "25 Октября, 09:15 - 09:33 (18 мин)", "6.8 км • 8.64 BYN", "Ул. Сурганова -> Ул. Притыцкого")
    ]
    ty = 145
    for model, date_time, metrics, route in trips:
        draw2.rounded_rectangle([70, ty, 430, ty + 95], radius=10, fill="#FFFFFF", outline="#E2E8F0", width=1)
        draw2.text((85, ty + 12), model, fill="#0F172A", font=get_font(12, bold=True))
        draw2.text((415, ty + 12), metrics.split("•")[1].strip(), fill="#1D4ED8", font=get_font(12, bold=True), anchor="rm")
        draw2.text((85, ty + 34), date_time, fill="#64748B", font=get_font(10))
        draw2.text((85, ty + 52), metrics.split("•")[0].strip(), fill="#0F172A", font=get_font(10))
        draw2.text((85, ty + 70), route, fill="#475569", font=get_font(9))
        ty += 110
        
    img2.save(os.path.join(ASSETS_DIR, "fig_5_9_trip_history.png"))
    print("Generated fig_5_9_trip_history.png")

    # 5.10 Logout Dialog & Flyout
    img3 = Image.new("RGB", (500, 680), "#F8FAFC")
    draw3 = ImageDraw.Draw(img3)
    draw_phone_frame(draw3, (50, 20, 450, 660), header_title="CarShare", status_time="15:35")
    # Dimmed background
    draw3.rectangle([54, 94, 446, 636], fill="#475569")
    
    # Dialog box
    draw3.rounded_rectangle([80, 240, 420, 420], radius=14, fill="#FFFFFF", outline="#E2E8F0")
    draw3.text((250, 275), "Выход из аккаунта", fill="#0F172A", font=get_font(15, bold=True), anchor="mm")
    draw3.text((250, 315), "Вы действительно хотите выйти?\nВсе сохраненные данные сессии\nбудут удалены из устройства.", fill="#64748B", font=get_font(11), anchor="mm")
    
    # Buttons
    draw3.rounded_rectangle([100, 360, 240, 400], radius=8, fill="#F1F5F9", outline="#CBD5E1")
    draw3.text((170, 380), "Отмена", fill="#334155", font=get_font(11, bold=True), anchor="mm")
    
    draw3.rounded_rectangle([260, 360, 400, 400], radius=8, fill="#DC2626")
    draw3.text((330, 380), "Выйти", fill="#FFFFFF", font=get_font(11, bold=True), anchor="mm")
    
    img3.save(os.path.join(ASSETS_DIR, "fig_5_10_logout_dialog.png"))
    print("Generated fig_5_10_logout_dialog.png")

if __name__ == "__main__":
    gen_anytime()
    gen_yandex()
    gen_citydrive()
    gen_auth_flow()
    gen_main_map()
    gen_car_details()
    gen_booking_and_trip()
    gen_billing_profile()
    gen_remaining_screens()
    print("Part 2 diagrams generated successfully.")
