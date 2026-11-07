import os
import math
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

def draw_arrow(draw, start, end, color="#112347", width=2, arrow_size=8):
    draw.line([start, end], fill=color, width=width)
    x1, y1 = start
    x2, y2 = end
    angle = math.atan2(y2 - y1, x2 - x1)
    x_arr1 = x2 - arrow_size * math.cos(angle - math.pi / 6)
    y_arr1 = y2 - arrow_size * math.sin(angle - math.pi / 6)
    x_arr2 = x2 - arrow_size * math.cos(angle + math.pi / 6)
    y_arr2 = y2 - arrow_size * math.sin(angle + math.pi / 6)
    draw.polygon([(x2, y2), (x_arr1, y_arr1), (x_arr2, y_arr2)], fill=color)

def draw_table_card(draw, bbox, title, lines, header_bg="#112347"):
    x1, y1, x2, y2 = bbox
    header_h = 28
    draw.rounded_rectangle([x1, y1, x2, y2], radius=6, fill="#FFFFFF", outline="#78909C", width=2)
    draw.rounded_rectangle([x1, y1, x2, y1 + header_h], radius=6, fill=header_bg)
    draw.rectangle([x1, y1 + header_h - 6, x2, y1 + header_h], fill=header_bg)
    draw.text((x1 + 8, y1 + 6), title, fill="#FFFFFF", font=get_font(12, bold=True))
    
    cur_y = y1 + header_h + 6
    font_fld = get_font(11, bold=False)
    font_badge = get_font(10, bold=True)
    for item in lines:
        if isinstance(item, tuple):
            tag, name, dtype = item
            color = "#C62828" if "PK" in tag else ("#1565C0" if "FK" in tag else "#546E7A")
            draw.text((x1 + 6, cur_y), tag, fill=color, font=font_badge)
            draw.text((x1 + 32, cur_y), name, fill="#263238", font=font_fld)
            draw.text((x2 - 75, cur_y), dtype, fill="#78909C", font=font_fld)
        else:
            draw.text((x1 + 8, cur_y), str(item), fill="#37474F", font=font_fld)
        cur_y += 18

# 1. FIG 1.4: DATABASE SCHEMA
def gen_db_schema():
    img = Image.new("RGB", (1280, 820), "#F8FAFC")
    draw = ImageDraw.Draw(img)
    
    draw.text((40, 20), "Схема базы данных сервиса каршеринга (PostgreSQL)", fill="#0F172A", font=get_font(20, bold=True))
    draw.text((40, 48), "Реляционные связи и нормализованная структура сущностей (PK - первичный ключ, FK - внешний ключ)", fill="#64748B", font=get_font(13))
    
    draw_table_card(draw, (40, 80, 280, 260), "users", [
        ("PK", "id", "SERIAL"),
        (" ", "phone", "VARCHAR(20)"),
        (" ", "email", "VARCHAR(100)"),
        (" ", "password_hash", "TEXT"),
        ("FK", "role_id", "INT"),
        (" ", "created_at", "TIMESTAMP"),
        (" ", "is_active", "BOOLEAN")
    ], header_bg="#1E3A8A")
    
    draw_table_card(draw, (40, 290, 280, 410), "roles", [
        ("PK", "id", "SERIAL"),
        (" ", "name", "VARCHAR(50)"),
        (" ", "description", "TEXT")
    ], header_bg="#475569")
    
    draw_table_card(draw, (330, 80, 580, 290), "clients", [
        ("PK", "id", "SERIAL"),
        ("FK", "user_id", "INT"),
        (" ", "name", "VARCHAR(100)"),
        (" ", "surname", "VARCHAR(100)"),
        (" ", "rating", "NUMERIC(3,2)"),
        (" ", "bonus_balance", "NUMERIC(10,2)"),
        (" ", "is_verified", "BOOLEAN"),
        (" ", "created_at", "TIMESTAMP")
    ], header_bg="#1E3A8A")
    
    draw_table_card(draw, (330, 320, 580, 530), "client_documents", [
        ("PK", "id", "SERIAL"),
        ("FK", "client_id", "INT"),
        (" ", "doc_number", "VARCHAR(50)"),
        (" ", "category", "VARCHAR(20)"),
        (" ", "issue_date", "DATE"),
        (" ", "expiry_date", "DATE"),
        (" ", "photo_url", "TEXT"),
        (" ", "verification_status", "INT")
    ], header_bg="#334155")
    
    draw_table_card(draw, (630, 80, 920, 370), "cars", [
        ("PK", "id", "SERIAL"),
        (" ", "model", "VARCHAR(100)"),
        (" ", "license_plate", "VARCHAR(20)"),
        ("FK", "category_id", "INT"),
        ("FK", "status_id", "INT"),
        ("FK", "tariff_id", "INT"),
        ("FK", "spec_id", "INT"),
        (" ", "latitude", "DOUBLE PREC."),
        (" ", "longitude", "DOUBLE PREC."),
        (" ", "fuel_level", "INT"),
        (" ", "cleanliness_score", "INT"),
        (" ", "image_url", "TEXT")
    ], header_bg="#0D9488")
    
    draw_table_card(draw, (630, 400, 920, 530), "tariffs", [
        ("PK", "id", "SERIAL"),
        (" ", "name", "VARCHAR(50)"),
        (" ", "price_per_minute", "NUMERIC(8,2)"),
        (" ", "price_per_km", "NUMERIC(8,2)"),
        (" ", "price_per_day", "NUMERIC(8,2)")
    ], header_bg="#059669")
    
    draw_table_card(draw, (970, 80, 1240, 290), "bookings", [
        ("PK", "id", "SERIAL"),
        ("FK", "client_id", "INT"),
        ("FK", "car_id", "INT"),
        (" ", "start_time", "TIMESTAMP"),
        (" ", "end_time", "TIMESTAMP"),
        ("FK", "status_id", "INT"),
        (" ", "is_free_period", "BOOLEAN")
    ], header_bg="#D97706")
    
    draw_table_card(draw, (970, 320, 1240, 580), "trips", [
        ("PK", "id", "SERIAL"),
        ("FK", "booking_id", "INT"),
        ("FK", "client_id", "INT"),
        ("FK", "car_id", "INT"),
        (" ", "start_time", "TIMESTAMP"),
        (" ", "end_time", "TIMESTAMP"),
        (" ", "distance_km", "NUMERIC(8,2)"),
        (" ", "start_address", "TEXT"),
        (" ", "end_address", "TEXT"),
        ("FK", "status_id", "INT"),
        (" ", "pause_duration", "INTERVAL")
    ], header_bg="#B45309")
    
    draw_table_card(draw, (630, 560, 920, 780), "bills", [
        ("PK", "id", "SERIAL"),
        ("FK", "trip_id", "INT"),
        ("FK", "client_id", "INT"),
        (" ", "total_amount", "NUMERIC(10,2)"),
        (" ", "remaining_amount", "NUMERIC(10,2)"),
        ("FK", "promocode_id", "INT"),
        (" ", "status_id", "INT"),
        (" ", "created_at", "TIMESTAMP")
    ], header_bg="#4338CA")
    
    draw_table_card(draw, (970, 610, 1240, 780), "payments", [
        ("PK", "id", "SERIAL"),
        ("FK", "bill_id", "INT"),
        (" ", "amount", "NUMERIC(10,2)"),
        (" ", "payment_method", "VARCHAR(30)"),
        (" ", "transaction_ref", "VARCHAR(100)"),
        (" ", "paid_at", "TIMESTAMP")
    ], header_bg="#4338CA")
    
    draw_table_card(draw, (330, 560, 580, 720), "promocodes", [
        ("PK", "id", "SERIAL"),
        (" ", "code", "VARCHAR(30)"),
        (" ", "discount_percent", "INT"),
        (" ", "discount_fixed", "NUMERIC(8,2)"),
        (" ", "expires_at", "TIMESTAMP")
    ], header_bg="#0284C7")
    
    draw_table_card(draw, (40, 440, 280, 600), "specifications_car", [
        ("PK", "id", "SERIAL"),
        (" ", "transmission", "VARCHAR(30)"),
        (" ", "fuel_type", "VARCHAR(30)"),
        (" ", "engine_capacity", "NUMERIC(3,1)"),
        (" ", "seats_count", "INT")
    ], header_bg="#0284C7")
    
    draw_arrow(draw, (160, 260), (160, 290), color="#1E3A8A")
    draw_arrow(draw, (280, 130), (330, 130), color="#1E3A8A")
    draw_arrow(draw, (455, 290), (455, 320), color="#334155")
    draw_arrow(draw, (580, 150), (630, 150), color="#0D9488")
    draw_arrow(draw, (775, 400), (775, 370), color="#059669")
    draw_arrow(draw, (920, 150), (970, 150), color="#D97706")
    draw_arrow(draw, (1105, 290), (1105, 320), color="#B45309")
    draw_arrow(draw, (970, 450), (920, 600), color="#4338CA")
    draw_arrow(draw, (920, 670), (970, 670), color="#4338CA")
    draw_arrow(draw, (580, 630), (630, 630), color="#0284C7")
    
    img.save(os.path.join(ASSETS_DIR, "fig_1_4_db_schema.png"))
    print("Generated fig_1_4_db_schema.png")

# 2. FIG 2.1: ALGORITHM FLOWCHART
def gen_algorithm():
    img = Image.new("RGB", (900, 1080), "#FFFFFF")
    draw = ImageDraw.Draw(img)
    
    draw.text((40, 25), "Блок-схема алгоритма работы приложения CarShare", fill="#0F172A", font=get_font(18, bold=True))
    
    def draw_proc(box, text, fill="#EFF6FF", border="#3B82F6", bold=False):
        draw.rounded_rectangle(box, radius=8, fill=fill, outline=border, width=2)
        cx = (box[0] + box[2]) // 2
        cy = (box[1] + box[3]) // 2
        draw_centered_text(draw, (cx, cy), text, get_font(12, bold=bold), "#1E293B", line_height=18)
            
    def draw_cond(box, text):
        x1, y1, x2, y2 = box
        xm = (x1 + x2) // 2
        ym = (y1 + y2) // 2
        pts = [(xm, y1), (x2, ym), (xm, y2), (x1, ym)]
        draw.polygon(pts, fill="#FEF3C7", outline="#D97706", width=2)
        draw_centered_text(draw, (xm, ym), text, get_font(11, bold=True), "#78350F", line_height=16)

    # 1. Start
    draw_proc((350, 70, 550, 110), "Старт приложения\n(Запуск CarShare)", fill="#E2E8F0", border="#475569", bold=True)
    draw_arrow(draw, (450, 110), (450, 140))
    
    # 2. Check Auth
    draw_cond((330, 140, 570, 210), "JWT токен в\nSecureStorage валиден?")
    
    # No Auth -> Login / Register
    draw_arrow(draw, (330, 175), (180, 175))
    draw.text((250, 155), "Нет", fill="#DC2626", font=get_font(11, bold=True))
    draw_proc((70, 150, 290, 200), "Форма входа / Регистрация\n(SMS верификация + ВУ)")
    draw_arrow(draw, (180, 200), (180, 260))
    draw_proc((70, 260, 290, 305), "Успешная авторизация,\nсохранение токена")
    draw_arrow(draw, (290, 280), (450, 280))
    
    # Yes Auth
    draw_arrow(draw, (450, 210), (450, 250))
    draw.text((460, 220), "Да", fill="#16A34A", font=get_font(11, bold=True))
    
    # 3. Main Screen (Map)
    draw_proc((330, 250, 570, 310), "Главный экран (MainPage)\nОтображение карты с CarPin авто", fill="#EFF6FF", border="#2563EB", bold=True)
    draw_arrow(draw, (450, 310), (450, 345))
    
    # 4. Select Car
    draw_proc((330, 345, 570, 395), "Выбор авто на карте,\nпросмотр карточки и тарифов")
    draw_arrow(draw, (450, 395), (450, 430))
    
    # 5. Booking
    draw_proc((330, 430, 570, 485), "Бронирование авто (BookingService)\nЗапуск бесплатного таймера (20 мин)", fill="#FEF3C7", border="#D97706")
    draw_arrow(draw, (450, 485), (450, 520))
    
    # 6. Condition Start or Cancel
    draw_cond((330, 520, 570, 580), "Клиент подошел к авто\nи нажал «Начать осмотр»?")
    
    draw_arrow(draw, (570, 550), (690, 550))
    draw.text((610, 535), "Нет / Истекло", fill="#DC2626", font=get_font(10, bold=True))
    draw_proc((690, 530, 860, 570), "Отмена бронирования,\nавто снова доступно")
    draw_arrow(draw, (775, 530), (775, 280))
    draw_arrow(draw, (775, 280), (570, 280))
    
    draw_arrow(draw, (450, 580), (450, 615))
    draw.text((460, 590), "Да", fill="#16A34A", font=get_font(11, bold=True))
    
    # 7. Acceptance Photos
    draw_proc((330, 615, 570, 665), "Фотофиксация состояния ТС\nи принятие условий аренды")
    draw_arrow(draw, (450, 665), (450, 700))
    
    # 8. Start Trip & Active Tracking
    draw_proc((310, 700, 590, 765), "Старт поездки (CurrentTripPage)\nПериодический GPS-трекинг (12 сек)\nПодсчет дистанции и времени", fill="#DCFCE7", border="#16A34A", bold=True)
    draw_arrow(draw, (450, 765), (450, 800))
    
    # 9. Condition Finish Trip
    draw_cond((330, 800, 570, 865), "Парковка в разрешенной зоне\nи нажатие «Завершить»?")
    draw_arrow(draw, (450, 865), (450, 900))
    draw.text((460, 875), "Да", fill="#16A34A", font=get_font(11, bold=True))
    
    # 10. Generate Bill & Pay
    draw_proc((320, 900, 580, 960), "Формирование счета (BillService)\nВвод промокода, выбор оплаты\n(Банковская карта / ЕРИП)", fill="#EDE9FE", border="#7C3AED")
    draw_arrow(draw, (450, 960), (450, 995))
    
    # 11. End
    draw_proc((350, 995, 550, 1040), "Завершение сессии\nПереход на главную / Историю", fill="#E2E8F0", border="#475569", bold=True)
    
    img.save(os.path.join(ASSETS_DIR, "fig_2_1_algorithm.png"))
    print("Generated fig_2_1_algorithm.png")

# 3. FIG 2.2: USE CASE DIAGRAM
def gen_use_case():
    img = Image.new("RGB", (1000, 720), "#FFFFFF")
    draw = ImageDraw.Draw(img)
    
    draw.text((40, 20), "Диаграмма вариантов использования (UML Use Case) мобильного приложения", fill="#0F172A", font=get_font(18, bold=True))
    
    draw.rounded_rectangle([220, 60, 950, 690], radius=12, fill="#F8FAFC", outline="#94A3B8", width=2)
    draw.text((240, 75), "Мобильное приложение CarShare (.NET MAUI)", fill="#475569", font=get_font(13, bold=True))
    
    def draw_actor(x, y, name):
        draw.ellipse([x - 18, y - 35, x + 18, y], outline="#1E293B", width=2, fill="#FFFFFF")
        draw.line([x, y, x, y + 35], fill="#1E293B", width=2)
        draw.line([x - 25, y + 12, x + 25, y + 12], fill="#1E293B", width=2)
        draw.line([x, y + 35, x - 20, y + 70], fill="#1E293B", width=2)
        draw.line([x, y + 35, x + 20, y + 70], fill="#1E293B", width=2)
        draw_centered_text(draw, (x, y + 85), name, get_font(12, bold=True), "#0F172A", line_height=16)

    draw_actor(110, 320, "Клиент\n(Пользователь)")
    
    cases = [
        (370, 120, "Авторизация по SMS"),
        (370, 180, "Регистрация и загрузка ВУ"),
        (370, 240, "Поиск авто на карте и фильтры"),
        (370, 300, "Просмотр карточки ТС и тарифа"),
        (370, 360, "Бронирование авто (таймер 20 мин)"),
        (370, 420, "Фотоприемка перед поездкой"),
        (370, 480, "Управление активной поездкой"),
        (370, 540, "Завершение аренды на парковке"),
        (370, 600, "Оплата счета (Карта / ЕРИП)"),
        (370, 660, "Просмотр истории поездок"),
        # Extensions / Includes
        (730, 240, "Выбор категории авто\n<<extend>>"),
        (730, 360, "Отмена бронирования\n<<extend>>"),
        (730, 480, "GPS-телеметрия поездки\n<<include>>"),
        (730, 600, "Применение промокода\n<<extend>>")
    ]
    
    def draw_ellipse_case(x, y, text):
        w = 120 if "\n" not in text else 130
        h = 24 if "\n" not in text else 30
        draw.ellipse([x - w, y - h, x + w, y + h], fill="#EFF6FF", outline="#2563EB", width=2)
        color = "#1E40AF" if "<<" not in text else "#7C3AED"
        f = get_font(11, bold=True if "<<" in text else False)
        draw_centered_text(draw, (x, y), text, f, color, line_height=15)

    for cx, cy, text in cases:
        draw_ellipse_case(cx, cy, text)
        
    for idx in range(10):
        _, cy, _ = cases[idx]
        draw.line([(140, 340), (250, cy)], fill="#475569", width=1)
        
    def draw_dashed_arrow(p1, p2):
        draw.line([p1, p2], fill="#7C3AED", width=2)
        draw_arrow(draw, p1, p2, color="#7C3AED", width=2, arrow_size=6)
        
    draw_dashed_arrow((490, 240), (600, 240))
    draw_dashed_arrow((490, 360), (600, 360))
    draw_dashed_arrow((490, 480), (600, 480))
    draw_dashed_arrow((490, 600), (600, 600))
    
    img.save(os.path.join(ASSETS_DIR, "fig_2_2_use_case.png"))
    print("Generated fig_2_2_use_case.png")

# 4. FIG 2.3: ACTIVITY DIAGRAM
def gen_activity():
    img = Image.new("RGB", (1000, 840), "#FFFFFF")
    draw = ImageDraw.Draw(img)
    
    draw.text((40, 20), "Диаграмма деятельности (Activity Diagram) цикла аренды авто", fill="#0F172A", font=get_font(18, bold=True))
    
    col_w = 300
    lanes = [
        (40, "Пользователь (Клиент)", "#EFF6FF", "#1E3A8A"),
        (350, "Мобильное приложение (CarShare)", "#F0FDF4", "#166534"),
        (660, "Серверный бэкенд (ASP.NET Core / API)", "#FAF5FF", "#6B21A8")
    ]
    for x, title, bg, tc in lanes:
        draw.rounded_rectangle([x, 60, x + col_w, 800], radius=8, fill=bg, outline="#CBD5E1", width=2)
        draw.rectangle([x, 60, x + col_w, 100], fill=tc)
        draw_centered_text(draw, (x + col_w // 2, 80), title, get_font(12, bold=True), "#FFFFFF")

    def act_box(x, y, w, h, text, fill="#FFFFFF", border="#2563EB"):
        draw.rounded_rectangle([x - w // 2, y - h // 2, x + w // 2, y + h // 2], radius=6, fill=fill, outline=border, width=2)
        draw_centered_text(draw, (x, y), text, get_font(11), "#1E293B", line_height=15)

    # 1. Start node
    draw.ellipse([190 - 12, 130 - 12, 190 + 12, 130 + 12], fill="#0F172A")
    draw_arrow(draw, (190, 142), (190, 170))
    
    # 2. Select car
    act_box(190, 190, 200, 40, "Выбор авто на карте\nи тарифа (мин/км/сутки)")
    draw_arrow(draw, (190, 210), (190, 250))
    
    # 3. Tap Book
    act_box(190, 270, 200, 40, "Нажатие кнопки\n«Забронировать»")
    draw_arrow(draw, (290, 270), (490, 270))
    
    # 4. App handles Booking
    act_box(500, 270, 200, 40, "Проверка авторизации,\nотправка BookingsRequest")
    draw_arrow(draw, (600, 270), (810, 270))
    
    # 5. Server reserves car
    act_box(810, 270, 220, 50, "Создание брони в БД,\nсмена статуса авто на InBooking,\nстарт 20-мин таймера")
    draw_arrow(draw, (810, 295), (810, 350))
    draw_arrow(draw, (810, 350), (600, 350))
    
    # 6. App shows Booking Screen
    act_box(500, 350, 200, 40, "Отображение таймера,\nмаршрута к авто и фото")
    draw_arrow(draw, (400, 350), (190, 350))
    
    # 7. User approaches & inspects
    act_box(190, 350, 200, 40, "Подход к автомобилю,\nфотофиксация повреждений")
    draw_arrow(draw, (190, 370), (190, 430))
    
    # 8. Tap Start Trip
    act_box(190, 450, 200, 40, "Нажатие «Начать поездку»")
    draw_arrow(draw, (290, 450), (490, 450))
    
    # 9. App starts trip & telematics
    act_box(500, 450, 210, 50, "Открытие дверей авто,\nзапуск фонового GPS-трекинга\nи таймера поездки")
    draw_arrow(draw, (605, 450), (810, 450))
    
    # 10. Server sets in-trip
    act_box(810, 450, 220, 50, "Создание записи Trip в БД,\nсмена статуса авто на InTrip,\nприем GPS-координат")
    draw_arrow(draw, (810, 475), (810, 540))
    draw_arrow(draw, (810, 540), (600, 540))
    
    # 11. Driving & App tracking
    act_box(500, 540, 200, 40, "Отображение времени, км,\nтекущей стоимости на экране")
    draw_arrow(draw, (400, 540), (190, 540))
    
    # 12. User finishes trip
    act_box(190, 540, 200, 40, "Парковка в разрешенной зоне,\nнажатие «Завершить поездку»")
    draw_arrow(draw, (190, 560), (190, 620))
    
    # 13. App requests finish
    act_box(500, 620, 210, 40, "Блокировка замков авто,\nотправка FinishTripRequest")
    draw_arrow(draw, (605, 620), (810, 620))
    
    # 14. Server calculates bill
    act_box(810, 620, 220, 50, "Расчет итоговой суммы,\nформирование записи Bill,\nосвобождение авто")
    draw_arrow(draw, (810, 645), (810, 710))
    draw_arrow(draw, (810, 710), (600, 710))
    
    # 15. Bill & Payment
    act_box(500, 710, 200, 40, "Переход на экран оплаты\n(счет, промокод, карта/ЕРИП)")
    draw_arrow(draw, (400, 710), (190, 710))
    
    # 16. User pays
    act_box(190, 710, 200, 40, "Оплата счета через\nбанковскую карту или ЕРИП")
    draw_arrow(draw, (190, 730), (190, 765))
    
    # 17. Final node
    draw.ellipse([190 - 15, 780 - 15, 190 + 15, 780 + 15], outline="#0F172A", width=2, fill="#FFFFFF")
    draw.ellipse([190 - 9, 780 - 9, 190 + 9, 780 + 9], fill="#0F172A")
    
    img.save(os.path.join(ASSETS_DIR, "fig_2_3_activity.png"))
    print("Generated fig_2_3_activity.png")

# 5. FIG 2.4: FULL SYSTEM ARCHITECTURE
def gen_architecture():
    img = Image.new("RGB", (1080, 700), "#FFFFFF")
    draw = ImageDraw.Draw(img)
    
    draw.text((40, 20), "Архитектурная модель взаимодействия клиентского приложения и сервера", fill="#0F172A", font=get_font(18, bold=True))
    
    def box_layer(bbox, title, subtitle, fill, border):
        draw.rounded_rectangle(bbox, radius=10, fill=fill, outline=border, width=2)
        draw.text((bbox[0] + 15, bbox[1] + 12), title, fill="#0F172A", font=get_font(14, bold=True))
        draw.text((bbox[0] + 15, bbox[1] + 32), subtitle, fill="#475569", font=get_font(11))
        
    box_layer([50, 70, 360, 650], "Мобильное приложение (Client)", ".NET MAUI (.NET 9) / C# 13 / XAML", "#F8FAFC", "#2563EB")
    
    draw.rounded_rectangle([70, 120, 340, 230], radius=8, fill="#EFF6FF", outline="#93C5FD", width=1)
    draw.text((85, 130), "Уровень представления (UI / XAML)", fill="#1E40AF", font=get_font(12, bold=True))
    draw.text((85, 150), "• MainPage (Карта, CarPin)\n• CarDetailsPage (Тарифы)\n• CurrentTripPage (Телеметрия)\n• BillPaymentPage (Счета)\n• ProfilePage / RegistrationPage", fill="#1E293B", font=get_font(11))
    
    draw.rounded_rectangle([70, 250, 340, 370], radius=8, fill="#EFF6FF", outline="#93C5FD", width=1)
    draw.text((85, 260), "Уровень моделей представления (MVVM)", fill="#1E40AF", font=get_font(12, bold=True))
    draw.text((85, 280), "• CommunityToolkit.Mvvm\n• [ObservableProperty], [RelayCommand]\n• MainViewModel, CarDetailsViewModel\n• CurrentTripViewModel, BillsViewModel\n• RegistrationViewModel (Валидация)", fill="#1E293B", font=get_font(11))
    
    draw.rounded_rectangle([70, 390, 340, 510], radius=8, fill="#EFF6FF", outline="#93C5FD", width=1)
    draw.text((85, 400), "Сетевые сервисы (Services & HTTP)", fill="#1E40AF", font=get_font(12, bold=True))
    draw.text((85, 420), "• AuthService, CarService, TripService\n• BookingService, BillService, PaymentService\n• AuthHttpMessageHandler (JWT Bearer)\n• ClientDocumentsService", fill="#1E293B", font=get_font(11))
    
    draw.rounded_rectangle([70, 530, 340, 630], radius=8, fill="#EFF6FF", outline="#93C5FD", width=1)
    draw.text((85, 540), "Локальные сервисы и хранилище", fill="#1E40AF", font=get_font(12, bold=True))
    draw.text((85, 560), "• SecureStorage (JWT токен доступа)\n• Preferences (Настройки хоста/порта)\n• Geolocation API (GPS координаты)\n• MediaPicker (Фото ВУ и приемки)", fill="#1E293B", font=get_font(11))
    
    draw.rounded_rectangle([400, 260, 480, 420], radius=8, fill="#FEF3C7", outline="#D97706", width=2)
    draw_centered_text(draw, (440, 340), "REST API\nHTTPS\nJSON\nJWT", get_font(12, bold=True), "#78350F", line_height=16)
    draw_arrow(draw, (340, 340), (400, 340), color="#D97706", width=3)
    draw_arrow(draw, (480, 340), (520, 340), color="#D97706", width=3)
    
    box_layer([520, 70, 790, 650], "Серверная часть (Backend API)", "ASP.NET Core 9 / Clean Architecture", "#F8FAFC", "#7C3AED")
    
    draw.rounded_rectangle([540, 120, 770, 230], radius=8, fill="#F5F3FF", outline="#C4B5FD", width=1)
    draw.text((555, 130), "Контроллеры API (Presentation)", fill="#6D28D9", font=get_font(12, bold=True))
    draw.text((555, 150), "• AuthController, CarsController\n• BookingsController, TripsController\n• BillsController, PaymentsController\n• ClientDocumentsController", fill="#1E293B", font=get_font(11))
    
    draw.rounded_rectangle([540, 250, 770, 370], radius=8, fill="#F5F3FF", outline="#C4B5FD", width=1)
    draw.text((555, 260), "Бизнес-логика (Application)", fill="#6D28D9", font=get_font(12, bold=True))
    draw.text((555, 280), "• BookingService, TripLifecycleService\n• BillingCalculationEngine\n• JwtTokenProvider, BCrypt Hashing\n• DTO Mappings & FluentValidation", fill="#1E293B", font=get_font(11))
    
    draw.rounded_rectangle([540, 390, 770, 510], radius=8, fill="#F5F3FF", outline="#C4B5FD", width=1)
    draw.text((555, 400), "Инфраструктура доступа к данным", fill="#6D28D9", font=get_font(12, bold=True))
    draw.text((555, 420), "• Entity Framework Core 9\n• CarsharingDbContext (Code-First)\n• Repository & UnitOfWork Patterns\n• PostgreSQL Npgsql Provider", fill="#1E293B", font=get_font(11))
    
    draw.rounded_rectangle([540, 530, 770, 630], radius=8, fill="#F5F3FF", outline="#C4B5FD", width=1)
    draw.text((555, 540), "Интеграции и хранилище файлов", fill="#6D28D9", font=get_font(12, bold=True))
    draw.text((555, 560), "• MinIO S3 SDK (Фото авто, сканы ВУ)\n• SMS Шлюз (Верификация кодов)\n• Платежный шлюз (Эквайринг, ЕРИП)", fill="#1E293B", font=get_font(11))
    
    box_layer([830, 160, 1040, 370], "База данных", "PostgreSQL 16", "#F0FDF4", "#16A34A")
    draw.text((850, 220), "• Реляционные таблицы\n• Транзакции Unit of Work\n• Геоданные и индексы\n• Хранение счетов и поездок", fill="#14532D", font=get_font(11))
    draw_arrow(draw, (770, 270), (830, 270), color="#16A34A", width=2)
    
    box_layer([830, 420, 1040, 600], "Объектное S3", "MinIO Storage", "#FFF1F2", "#E11D48")
    draw.text((850, 480), "• Сканы водительских прав\n• Фотографии приемки ТС\n• Изображения моделей авто", fill="#881337", font=get_font(11))
    draw_arrow(draw, (770, 510), (830, 510), color="#E11D48", width=2)
    
    img.save(os.path.join(ASSETS_DIR, "fig_2_4_architecture.png"))
    print("Generated fig_2_4_architecture.png")

# 6. FIG 2.5: MVVM PATTERN
def gen_mvvm():
    img = Image.new("RGB", (960, 480), "#FFFFFF")
    draw = ImageDraw.Draw(img)
    
    draw.text((40, 20), "Архитектурный паттерн MVVM в мобильном приложении CarsharingMobile", fill="#0F172A", font=get_font(18, bold=True))
    
    draw.rounded_rectangle([40, 80, 280, 420], radius=10, fill="#EFF6FF", outline="#2563EB", width=2)
    draw.text((60, 95), "Представление (View)", fill="#1E40AF", font=get_font(15, bold=True))
    draw.text((60, 120), "XAML разметка и Code-behind", fill="#475569", font=get_font(11))
    draw.text((60, 150), "• MainPage.xaml (Карта Maps)\n• CarDetailsPage.xaml (Карточка)\n• CurrentTripPage.xaml (Поездка)\n• BillPaymentPage.xaml (Оплата)\n• RegistrationPage.xaml (4 шага)\n• AppShell.xaml (Боковое меню)\n\nФункции:\n- Визуализация данных\n- Анимации и макеты\n- Передача действий в команды", fill="#1E293B", font=get_font(11))
    
    draw.rounded_rectangle([360, 80, 620, 420], radius=10, fill="#F0FDF4", outline="#16A34A", width=2)
    draw.text((380, 95), "Модель представления (ViewModel)", fill="#166534", font=get_font(15, bold=True))
    draw.text((380, 120), "CommunityToolkit.Mvvm", fill="#475569", font=get_font(11))
    draw.text((380, 150), "• MainViewModel\n• CarDetailsViewModel\n• CurrentTripViewModel\n• BillPaymentViewModel\n• RegistrationViewModel\n\nФункции:\n- [ObservableProperty] свойства\n- [RelayCommand] команды\n- Состояние экранов (IsBusy)\n- Валидация входных данных\n- Обращение к сервисам", fill="#1E293B", font=get_font(11))
    
    draw.rounded_rectangle([700, 80, 920, 420], radius=10, fill="#FAF5FF", outline="#7C3AED", width=2)
    draw.text((720, 95), "Модель (Model)", fill="#6D28D9", font=get_font(15, bold=True))
    draw.text((720, 120), "Данные и сервисы API", fill="#475569", font=get_font(11))
    draw.text((720, 150), "• Contracts (DTO):\n  - CarWithInfoDto\n  - CurrentTripDto\n  - BillWithInfoDto\n  - BookingsRequest\n• Services:\n  - AuthService\n  - CarService\n  - TripService\n  - BillService\n• SecureStorage\n• HttpClient (JSON/REST)", fill="#1E293B", font=get_font(11))
    
    draw_arrow(draw, (280, 200), (360, 200), color="#2563EB", width=2)
    draw_centered_text(draw, (320, 185), "Команды", get_font(10, bold=True), "#1E40AF")
    
    draw_arrow(draw, (360, 250), (280, 250), color="#16A34A", width=2)
    draw_centered_text(draw, (320, 235), "Data Binding\n(Свойства)", get_font(10, bold=True), "#166534", line_height=14)
    
    draw_arrow(draw, (620, 200), (700, 200), color="#16A34A", width=2)
    draw_centered_text(draw, (660, 185), "Запросы", get_font(10, bold=True), "#166534")
    
    draw_arrow(draw, (700, 250), (620, 250), color="#7C3AED", width=2)
    draw_centered_text(draw, (660, 235), "DTO данные", get_font(10, bold=True), "#6D28D9")
    
    img.save(os.path.join(ASSETS_DIR, "fig_2_5_mvvm.png"))
    print("Generated fig_2_5_mvvm.png")

# 7. FIG 3.1: PROJECT STRUCTURE
def gen_project_structure():
    img = Image.new("RGB", (960, 680), "#FFFFFF")
    draw = ImageDraw.Draw(img)
    
    draw.text((40, 20), "Физическая структура проекта CarsharingMobile (.NET MAUI)", fill="#0F172A", font=get_font(18, bold=True))
    
    modules = [
        ("Views/ (Экраны XAML)", [
            "MainPage.xaml — Карта с маркерами авто и поиском",
            "CarDetailsPage.xaml — Карточка выбранного ТС и тариф",
            "CurrentTripPage.xaml — Панель активной поездки с трекингом",
            "BillPaymentPage.xaml — Детализация и оплата счета (карта/ЕРИП)",
            "BillsPage.xaml — Список всех выставленных счетов",
            "LoginPage.xaml — Форма авторизации пользователя",
            "RegistrationPage.xaml — Многошаговая регистрация (4 шага)",
            "ProfilePage.xaml — Личный кабинет и статистика",
            "DocumentsPage.xaml — Управление водительским удостоверением",
            "TripHistoryPage.xaml / TripDetailsPage.xaml — Архив поездок",
            "TipsPage.xaml — Подсказки и правила сервиса"
        ], "#EFF6FF", "#1D4ED8"),
        
        ("ViewModels/ (Модели представления MVVM)", [
            "MainViewModel.cs — Управление картографией и фильтрами ТС",
            "CarDetailsViewModel.cs — Логика тарифов и перехода к бронированию",
            "CurrentTripViewModel.cs — GPS-трекинг (12 сек), завершение поездки",
            "BillPaymentViewModel.cs / BillsViewModel.cs — Расчет долга и оплат",
            "RegistrationViewModel.cs — Пошаговая валидация и загрузка прав",
            "ProfileViewModel.cs / DocumentsViewModel.cs — Профиль и верификация",
            "TripHistoryViewModel.cs / TripDetailsViewModel.cs — История поездок",
            "AppShellViewModel.cs — Навигационное меню Flyout и выход"
        ], "#F0FDF4", "#15803D"),
        
        ("Services/ & Extensions/ (Сервисы и сетевой стек)", [
            "AuthService.cs — Вход, СМС-верификация, регистрация",
            "CarService.cs — Получение авто, фильтрация, кэширование фото",
            "BookingService.cs & BookingStateService.cs — Управление бронью",
            "TripService.cs — Старт, обновление телеметрии, завершение поездки",
            "BillService.cs & PaymentService.cs — Счета, промокоды, транзакции",
            "AuthHttpMessageHandler.cs — Инъекция заголовка Authorization: Bearer",
            "ApiConfig.cs — Динамическое определение IP-адреса хоста",
            "CarPin.cs — Кастомный маркер автомобиля на карте Google Maps"
        ], "#FAF5FF", "#7E22CE"),
        
        ("Resources/ & Platforms/ (Ресурсы и платформенный код)", [
            "Resources/Images/ — Векторные и растровые иконки (car_pin, logo)",
            "Resources/Styles/ — Цветовые палитры (Colors.xaml, Styles.xaml)",
            "Resources/Splash/ — Векторная заставка при запуске приложения",
            "Platforms/Android/ — Нативные обработчики Google Maps (MapHandler)",
            "CarsharingMobile.csproj — Манифест сборки, SDK и NuGet-зависимости",
            "MauiProgram.cs — Конфигурация DI-контейнера и обработчиков"
        ], "#FFFBEB", "#B45309")
    ]
    
    y = 65
    for title, items, fill, tc in modules:
        draw.rounded_rectangle([40, y, 920, y + 135], radius=8, fill=fill, outline=tc, width=2)
        draw.text((55, y + 10), title, fill=tc, font=get_font(13, bold=True))
        
        col1 = items[:len(items)//2 + len(items)%2]
        col2 = items[len(items)//2 + len(items)%2:]
        
        iy = y + 32
        for item in col1:
            draw.text((60, iy), "• " + item, fill="#1E293B", font=get_font(10))
            iy += 17
            
        iy = y + 32
        for item in col2:
            draw.text((490, iy), "• " + item, fill="#1E293B", font=get_font(10))
            iy += 17
            
        y += 150
        
    img.save(os.path.join(ASSETS_DIR, "fig_3_1_project_structure.png"))
    print("Generated fig_3_1_project_structure.png")

if __name__ == "__main__":
    gen_db_schema()
    gen_algorithm()
    gen_use_case()
    gen_activity()
    gen_architecture()
    gen_mvvm()
    gen_project_structure()
    print("Part 1 complete successfully.")
