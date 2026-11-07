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

def draw_arrow(draw, pt1, pt2, width=2, arrow_size=7):
    x1, y1 = pt1
    x2, y2 = pt2
    draw.line([pt1, pt2], fill="#000000", width=width)
    import math
    angle = math.atan2(y2 - y1, x2 - x1)
    p1 = (x2 - arrow_size * math.cos(angle - math.pi / 6),
          y2 - arrow_size * math.sin(angle - math.pi / 6))
    p2 = (x2 - arrow_size * math.cos(angle + math.pi / 6),
          y2 - arrow_size * math.sin(angle + math.pi / 6))
    draw.polygon([pt2, p1, p2], fill="#000000")

def draw_centered_text(draw, center, text, font, fill="#000000", line_height=16):
    lines = text.split("\n")
    total_h = len(lines) * line_height
    start_y = center[1] - total_h // 2
    for i, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=font)
        w = bbox[2] - bbox[0]
        x = center[0] - w // 2
        y = start_y + i * line_height
        draw.text((x, y), line, font=font, fill=fill)

def gen_clean_bw_algorithm():
    # 3-column layout:
    # Column 1 (x: 40..310, cx=175): Start -> Auth check -> Map -> Select car -> Book
    # Channel 1 at x=375: Transition from Booking to Inspection
    # Column 2 (x: 440..710, cx=575): Inspection -> Photos -> Unlock -> Active Trip -> Finish -> Lock
    # Channel 2 at x=770: Transition from Lock to Billing
    # Column 3 (x: 810..1060, cx=935): Bill calc -> Promo -> Card payment -> History -> End
    W, H = 1100, 780
    img = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    def draw_term(box, text):
        draw.rounded_rectangle(box, radius=18, fill="#FFFFFF", outline="#000000", width=2)
        cx = (box[0] + box[2]) // 2
        cy = (box[1] + box[3]) // 2
        draw_centered_text(draw, (cx, cy), text, get_font(12, bold=True), "#000000", line_height=16)

    def draw_proc(box, text):
        draw.rectangle(box, fill="#FFFFFF", outline="#000000", width=2)
        cx = (box[0] + box[2]) // 2
        cy = (box[1] + box[3]) // 2
        draw_centered_text(draw, (cx, cy), text, get_font(11, bold=False), "#000000", line_height=16)

    def draw_cond(box, text):
        x1, y1, x2, y2 = box
        xm = (x1 + x2) // 2
        ym = (y1 + y2) // 2
        pts = [(xm, y1), (x2, ym), (xm, y2), (x1, ym)]
        draw.polygon(pts, fill="#FFFFFF", outline="#000000", width=2)
        draw_centered_text(draw, (xm, ym), text, get_font(11, bold=True), "#000000", line_height=15)

    # --- COLUMN 1: Initialisation & Booking ---
    # 1. Start
    draw_term((65, 30, 285, 75), "Начало работы\n(Запуск CarShare)")
    draw_arrow(draw, (175, 75), (175, 115))

    # 2. Check Auth
    draw_cond((45, 115, 305, 185), "JWT токен в\nSecureStorage валиден?")

    # Branch: No -> Login / Register side branch
    draw_arrow(draw, (305, 150), (370, 150))
    draw_arrow(draw, (370, 150), (370, 215))
    draw.text((315, 130), "Нет", fill="#000000", font=get_font(11, bold=True))
    draw_proc((270, 215, 395, 275), "Авторизация /\nРегистрация (SMS)")
    # Re-entry to map
    draw_arrow(draw, (332, 275), (332, 335))
    draw_arrow(draw, (332, 335), (285, 335))

    # Branch: Yes -> Go straight to Map
    draw_arrow(draw, (175, 185), (175, 305))
    draw.text((185, 230), "Да", fill="#000000", font=get_font(11, bold=True))

    # 3. Main Screen (Map)
    draw_proc((65, 305, 285, 365), "Главный экран: загрузка\nкарты и автопарка (Pins)")
    draw_arrow(draw, (175, 365), (175, 415))

    # 4. Select Car
    draw_proc((65, 415, 285, 475), "Выбор автомобиля\nи тарифа (мин/км/сутки)")
    draw_arrow(draw, (175, 475), (175, 525))

    # 5. Booking
    draw_proc((65, 525, 285, 595), "Бронирование авто\n(API: статус Reserved,\nтаймер 20 минут)")
    
    # Transition Col 1 -> Col 2 via bottom channel
    draw.line([(175, 595), (175, 640)], fill="#000000", width=2)
    draw.line([(175, 640), (410, 640)], fill="#000000", width=2)
    draw.line([(410, 640), (410, 45)], fill="#000000", width=2)
    draw_arrow(draw, (410, 45), (465, 45))

    # --- COLUMN 2: Inspection & Active Trip ---
    # 6. Inspection check
    draw_cond((465, 15, 685, 75), "Кузов без повреждений\n(Осмотр авто)?")
    
    # Branch No: Cancel booking -> Loop back to Map
    draw.line([(685, 45), (715, 45)], fill="#000000", width=2)
    draw.line([(715, 45), (715, 15)], fill="#000000", width=2)
    draw.line([(715, 15), (20, 15)], fill="#000000", width=2)
    draw.line([(20, 15), (20, 335)], fill="#000000", width=2)
    draw_arrow(draw, (20, 335), (65, 335))
    draw.text((690, 25), "Нет", fill="#000000", font=get_font(11, bold=True))

    # Branch Yes: Start inspection & Trip
    draw_arrow(draw, (575, 75), (575, 115))
    draw.text((585, 85), "Да", fill="#000000", font=get_font(11, bold=True))

    # 7. Photo acceptance
    draw_proc((465, 115, 685, 175), "Фотоприемка: съемка\n4 ракурсов кузова (MinIO)")
    draw_arrow(draw, (575, 175), (575, 215))

    # 8. Start Trip & Unlock
    draw_proc((465, 215, 685, 275), "Открытие замков дверей\nи создание сессии аренды")
    draw_arrow(draw, (575, 275), (575, 315))

    # 9. Active Trip Loop (Telemetry & GPS)
    draw_proc((465, 315, 685, 385), "Активная поездка: фоновый\nGPS трекинг (каждые 12с)\nи поминутный расчет")
    draw_arrow(draw, (575, 385), (575, 425))

    # 10. Finish Trip Check
    draw_cond((465, 425, 685, 495), "Пользователь нажал\n«Завершить поездку»\nв зоне парковки?")

    # Branch No: Continue trip
    draw.line([(685, 460), (705, 460)], fill="#000000", width=2)
    draw.line([(705, 460), (705, 350)], fill="#000000", width=2)
    draw_arrow(draw, (705, 350), (685, 350))
    draw.text((688, 440), "Нет", fill="#000000", font=get_font(11, bold=True))

    # Branch Yes: Lock Doors & Finish
    draw_arrow(draw, (575, 495), (575, 545))
    draw.text((585, 510), "Да", fill="#000000", font=get_font(11, bold=True))

    draw_proc((465, 545, 685, 605), "Блокировка замков дверей,\nфиксация пробега и времени")

    # Transition Col 2 -> Col 3 via channel at x=755
    draw.line([(575, 605), (575, 640)], fill="#000000", width=2)
    draw.line([(575, 640), (755, 640)], fill="#000000", width=2)
    draw.line([(755, 640), (755, 140)], fill="#000000", width=2)
    draw_arrow(draw, (755, 140), (810, 140))

    # --- COLUMN 3: Billing & End ---
    # 11. Bill Calculation
    draw_proc((810, 110, 1050, 170), "Генерация счета (Bill):\nрасчет тарифа и пробега")
    draw_arrow(draw, (930, 170), (930, 215))

    # 12. Promo code check
    draw_cond((810, 215, 1050, 285), "Введен валидный\nпромокод скидки?")

    # Branch Yes: apply discount
    draw_arrow(draw, (930, 285), (930, 335))
    draw.text((940, 295), "Да", fill="#000000", font=get_font(11, bold=True))
    draw_proc((810, 335, 1050, 385), "Пересчет итоговой суммы\nс учетом скидки")
    draw_arrow(draw, (930, 385), (930, 425))

    # Branch No: bypass discount
    draw.line([(1050, 250), (1075, 250)], fill="#000000", width=2)
    draw.line([(1075, 250), (1075, 425)], fill="#000000", width=2)
    draw_arrow(draw, (1075, 425), (930, 425))
    draw.text((1052, 230), "Нет", fill="#000000", font=get_font(11, bold=True))

    # 13. Payment
    draw_proc((810, 425, 1050, 485), "Оплата счета (эквайринг /\nбанковская карта / ЕРИП)")
    draw_arrow(draw, (930, 485), (930, 525))

    # 14. Save History
    draw_proc((810, 525, 1050, 585), "Перевод счета в статус Paid,\nсохранение в историю")
    draw_arrow(draw, (930, 585), (930, 625))

    # 15. End
    draw_term((830, 625, 1030, 670), "Конец процесса\n(Возврат на главную)")

    out_path = os.path.join(ASSETS_DIR, "fig_2_1_algorithm.png")
    img.save(out_path)
    print(f"Generated clean B&W {out_path} ({W}x{H})")

def gen_clean_bw_architecture():
    W, H = 1080, 620
    img = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    def box_layer(bbox, title, subtitle):
        draw.rectangle(bbox, fill="#FFFFFF", outline="#000000", width=2)
        draw.text((bbox[0] + 15, bbox[1] + 10), title, fill="#000000", font=get_font(13, bold=True))
        draw.text((bbox[0] + 15, bbox[1] + 28), subtitle, fill="#000000", font=get_font(10))

    def sub_box(bbox, title, items_text):
        draw.rectangle(bbox, fill="#FFFFFF", outline="#000000", width=1)
        draw.text((bbox[0] + 10, bbox[1] + 6), title, fill="#000000", font=get_font(11, bold=True))
        draw.text((bbox[0] + 10, bbox[1] + 24), items_text, fill="#000000", font=get_font(9), spacing=2)

    # 1. Client App
    box_layer([40, 20, 360, 595], "Мобильное приложение (Client)", ".NET MAUI (.NET 9) / C# 13 / XAML")
    sub_box([55, 65, 345, 185], "Уровень представления (UI / XAML)",
            "• MainPage (Карта, Pins авто)\n• CarDetailsPage (Тарифы, бронь)\n• CurrentTripPage (Телеметрия)\n• BillPaymentPage (Счета)\n• ProfilePage / RegistrationPage")

    sub_box([55, 195, 345, 315], "Уровень моделей представления (MVVM)",
            "• CommunityToolkit.Mvvm\n• [ObservableProperty], [RelayCommand]\n• MainViewModel, CarDetailsViewModel\n• CurrentTripViewModel, BillsViewModel\n• RegistrationViewModel (Валидация)")

    sub_box([55, 325, 345, 450], "Сетевые сервисы (Services & HTTP)",
            "• AuthService, CarService, TripService\n• BookingService, BillService, PaymentService\n• AuthHttpMessageHandler (JWT Bearer)\n• ClientDocumentsService")

    sub_box([55, 460, 345, 580], "Локальные сервисы и хранилище",
            "• SecureStorage (JWT токен доступа)\n• Preferences (Настройки хоста/порта)\n• Geolocation API (GPS координаты)\n• MediaPicker (Фото ВУ и кузова)")

    # REST API connector
    draw.rectangle([400, 240, 480, 370], fill="#FFFFFF", outline="#000000", width=2)
    draw_centered_text(draw, (440, 305), "REST API\nHTTPS\nJSON\nJWT", get_font(11, bold=True), "#000000", line_height=16)
    draw_arrow(draw, (360, 305), (400, 305), width=2)
    draw_arrow(draw, (480, 305), (520, 305), width=2)

    # 2. Server API
    box_layer([520, 20, 800, 595], "Серверная часть (Backend API)", "ASP.NET Core 9 / Clean Architecture")
    sub_box([535, 65, 785, 185], "Контроллеры API (Presentation)",
            "• AuthController, CarsController\n• BookingsController, TripsController\n• BillsController, PaymentsController\n• ClientDocumentsController")

    sub_box([535, 195, 785, 315], "Бизнес-логика (Application)",
            "• BookingService, TripLifecycleService\n• BillingCalculationEngine\n• JwtTokenProvider, BCrypt Hashing\n• DTO Mappings & FluentValidation")

    sub_box([535, 325, 785, 450], "Инфраструктура доступа к данным",
            "• Entity Framework Core 9\n• CarsharingDbContext (Code-First)\n• Repository & UnitOfWork Patterns\n• PostgreSQL Npgsql Provider")

    sub_box([535, 460, 785, 580], "Интеграции и хранилище файлов",
            "• MinIO S3 SDK (Фото авто, сканы ВУ)\n• SMS Шлюз (Верификация кодов)\n• Платежный шлюз (Эквайринг, ЕРИП)")

    # 3. DB & S3
    box_layer([840, 100, 1050, 300], "База данных", "PostgreSQL 16 / PostGIS")
    draw.text((855, 155), "• Реляционные таблицы\n• Транзакции Unit of Work\n• Геоданные и индексы\n• Хранение счетов и поездок", fill="#000000", font=get_font(10), spacing=3)
    draw_arrow(draw, (800, 200), (840, 200), width=2)

    box_layer([840, 340, 1050, 530], "Объектное хранилище", "MinIO Storage (S3)")
    draw.text((855, 395), "• Сканы водительских прав\n• Фотографии приемки ТС\n• Изображения моделей авто", fill="#000000", font=get_font(10), spacing=3)
    draw_arrow(draw, (800, 435), (840, 435), width=2)

    out_path = os.path.join(ASSETS_DIR, "fig_2_4_architecture.png")
    img.save(out_path)
    print(f"Generated clean B&W {out_path} ({W}x{H})")

def gen_clean_bw_mvvm():
    W, H = 940, 400
    img = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    def draw_card(bbox, title, subtitle, items_text):
        draw.rectangle(bbox, fill="#FFFFFF", outline="#000000", width=2)
        draw.text((bbox[0] + 15, bbox[1] + 12), title, fill="#000000", font=get_font(13, bold=True))
        draw.text((bbox[0] + 15, bbox[1] + 32), subtitle, fill="#000000", font=get_font(10))
        draw.line([(bbox[0] + 10, bbox[1] + 50), (bbox[2] - 10, bbox[1] + 50)], fill="#000000", width=1)
        draw.text((bbox[0] + 15, bbox[1] + 58), items_text, fill="#000000", font=get_font(9), spacing=3)

    # 1. View
    v_text = ("• MainPage.xaml (Карта Maps)\n"
              "• CarDetailsPage.xaml (Карточка)\n"
              "• CurrentTripPage.xaml (Поездка)\n"
              "• BillPaymentPage.xaml (Оплата)\n"
              "• RegistrationPage.xaml\n"
              "• AppShell.xaml (Боковое меню)\n\n"
              "Функции:\n"
              "- Визуализация данных\n"
              "- Анимации и макеты\n"
              "- Передача действий в команды")
    draw_card([30, 20, 280, 375], "Представление (View)", "XAML разметка и Code-behind", v_text)

    # 2. ViewModel
    vm_text = ("• MainViewModel\n"
               "• CarDetailsViewModel\n"
               "• CurrentTripViewModel\n"
               "• BillPaymentViewModel\n"
               "• RegistrationViewModel\n\n"
               "Функции:\n"
               "- [ObservableProperty] свойства\n"
               "- [RelayCommand] команды\n"
               "- Состояние экранов (IsBusy)\n"
               "- Валидация входных данных\n"
               "- Обращение к API сервисам")
    draw_card([345, 20, 615, 375], "Модель представления (VM)", "CommunityToolkit.Mvvm", vm_text)

    # 3. Model
    m_text = ("• Contracts (DTO):\n"
              "  - CarWithInfoDto\n"
              "  - CurrentTripDto\n"
              "  - BillWithInfoDto\n"
              "  - BookingsRequest\n"
              "• Services (API):\n"
              "  - AuthService, CarService\n"
              "  - TripService, BillService\n"
              "• Хранилище SecureStorage\n"
              "• Сетевой стек HttpClient")
    draw_card([680, 20, 915, 375], "Модель (Model)", "Данные и сервисы API", m_text)

    # Arrows View <-> ViewModel
    draw_arrow(draw, (280, 140), (345, 140), width=2)
    draw_centered_text(draw, (312, 125), "Команды", get_font(9, bold=True), "#000000")

    draw_arrow(draw, (345, 220), (280, 220), width=2)
    draw_centered_text(draw, (312, 205), "Data Binding\n(Свойства)", get_font(9, bold=True), "#000000", line_height=12)

    # Arrows ViewModel <-> Model
    draw_arrow(draw, (615, 140), (680, 140), width=2)
    draw_centered_text(draw, (647, 125), "Запросы", get_font(9, bold=True), "#000000")

    draw_arrow(draw, (680, 220), (615, 220), width=2)
    draw_centered_text(draw, (647, 205), "DTO данные", get_font(9, bold=True), "#000000")

    out_path = os.path.join(ASSETS_DIR, "fig_2_5_mvvm.png")
    img.save(out_path)
    print(f"Generated clean B&W {out_path} ({W}x{H})")

if __name__ == "__main__":
    gen_clean_bw_algorithm()
    gen_clean_bw_architecture()
    gen_clean_bw_mvvm()

