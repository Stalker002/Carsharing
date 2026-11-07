import os
from PIL import Image, ImageDraw, ImageFont

ASSETS_DIR = r"d:\Carsharing\Mobile\doc_assets"
FONT_PATH = r"C:\Windows\Fonts\arial.ttf"
FONT_BOLD_PATH = r"C:\Windows\Fonts\arialbd.ttf"

def get_font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD_PATH if bold else FONT_PATH, size)

# 1. IDE Diagram
img1 = Image.new("RGB", (960, 520), "#1E1E1E")
draw1 = ImageDraw.Draw(img1)
draw1.rectangle([0, 0, 960, 32], fill="#2D2D2D")
draw1.text((15, 8), "CarsharingMobile - Microsoft Visual Studio 2022 [.NET 9.0]", fill="#CCCCCC", font=get_font(11))
draw1.rectangle([0, 32, 960, 56], fill="#252526")
draw1.text((15, 38), "File   Edit   View   Git   Project   Build   Debug   Format   Tools   Window   Help", fill="#AAAAAA", font=get_font(10))

draw1.rectangle([0, 56, 260, 500], fill="#252526", outline="#333333")
draw1.text((15, 68), "Solution Explorer", fill="#E1E1E1", font=get_font(11, bold=True))
tree = [
    "v Solution CarsharingMobile (1 of 1 project)",
    "  v CarsharingMobile (net9.0-android)",
    "    > Dependencies (.NET MAUI 9, Toolkit)",
    "    v Views",
    "        MainPage.xaml",
    "        CurrentTripPage.xaml",
    "        CarDetailsPage.xaml",
    "        BillPaymentPage.xaml",
    "        RegistrationPage.xaml",
    "    v ViewModels",
    "        MainViewModel.cs",
    "        CurrentTripViewModel.cs",
    "        CarDetailsViewModel.cs",
    "    v Services",
    "        TripService.cs",
    "        BookingService.cs",
    "        AuthService.cs"
]
ty = 95
for item in tree:
    draw1.text((15, ty), item, fill="#4EC9B0" if item.endswith(".cs") else ("#DCDCAA" if item.endswith(".xaml") else "#CCCCCC"), font=get_font(10))
    ty += 22

draw1.rectangle([260, 56, 960, 500], fill="#1E1E1E")
draw1.rectangle([260, 56, 420, 84], fill="#1E1E1E")
draw1.text((275, 64), "CurrentTripViewModel.cs", fill="#FFFFFF", font=get_font(10, bold=True))
draw1.rectangle([421, 56, 560, 84], fill="#2D2D2D")
draw1.text((435, 64), "TripService.cs", fill="#888888", font=get_font(10))

code_lines = [
    "namespace CarsharingMobile.ViewModels;",
    "",
    "public partial class CurrentTripViewModel(TripService tripService) : ObservableObject",
    "{",
    "    private static readonly TimeSpan TrackingInterval = TimeSpan.FromSeconds(12);",
    "    private const double MinDistanceForSyncMeters = 15;",
    "    private CancellationTokenSource? _trackingCts;",
    "",
    "    [ObservableProperty] public partial bool IsBusy { get; set; }",
    "    [ObservableProperty] public partial string Title { get; set; } = \"Active Trip\";",
    "    [ObservableProperty] public partial string CarTitle { get; set; } = \"Audi A4\";",
    "    [ObservableProperty] public partial string CurrentLocationText { get; set; }",
    "    [ObservableProperty] public partial bool HasActiveTrip { get; set; }",
    "",
    "    [RelayCommand]",
    "    private async Task FinishTripAsync()",
    "    {",
    "        var location = await GetPreciseLocationAsync();",
    "        await tripService.FinishTripAsync(new FinishTripRequest(CurrentTrip.Id, location));",
    "        await Shell.Current.GoToAsync(nameof(BillPaymentPage));",
    "    }",
    "}"
]
cy = 95
for idx, l in enumerate(code_lines):
    draw1.text((270, cy), f"{idx+1:2d}", fill="#5A5A5A", font=get_font(9))
    draw1.text((300, cy), l, fill="#DCDCAA" if "(" in l else ("#4EC9B0" if "class" in l or "Task" in l else "#D4D4D4"), font=get_font(9))
    cy += 18

img1.save(os.path.join(ASSETS_DIR, "fig_2_4_ide.png"))
print("Generated fig_2_4_ide.png")

# 2. Database GUI (pgAdmin / DBeaver)
img2 = Image.new("RGB", (960, 520), "#F5F5F5")
draw2 = ImageDraw.Draw(img2)
draw2.rectangle([0, 0, 960, 32], fill="#336791")
draw2.text((15, 8), "pgAdmin 4 - PostgreSQL Database [carsharing_db on localhost:5432]", fill="#FFFFFF", font=get_font(11, bold=True))

draw2.rectangle([0, 32, 280, 520], fill="#FFFFFF", outline="#E0E0E0")
draw2.text((15, 45), "Browser (Object Tree)", fill="#336791", font=get_font(11, bold=True))
db_tree = [
    "v Servers (1)",
    "  v PostgreSQL 16 (Local Docker)",
    "    v Databases (1)",
    "      v carsharing_db",
    "        v Schemas (1)",
    "          v public",
    "            v Tables (18)",
    "                bills",
    "                bookings",
    "                cars",
    "                categories",
    "                client_documents",
    "                clients",
    "                payments",
    "                promocodes",
    "                tariffs",
    "                trips",
    "                users"
]
dty = 70
for item in db_tree:
    draw2.text((15, dty), item, fill="#1565C0" if "Tables" in item or "carsharing" in item else "#424242", font=get_font(10))
    dty += 22

draw2.rectangle([280, 32, 960, 220], fill="#FFFFFF", outline="#E0E0E0")
draw2.rectangle([280, 32, 960, 60], fill="#ECEFF1")
draw2.text((295, 40), "Query Editor: SELECT id, model, license_plate, status_id, latitude, longitude FROM cars;", fill="#37474F", font=get_font(10, bold=True))

table_headers = ["id", "model", "license_plate", "status", "latitude", "longitude", "tariff_id"]
table_rows = [
    ["1", "Audi A4 Quattro", "7TAX 8891", "Available", "53.9045", "27.5615", "1 (Поминутный)"],
    ["2", "Volkswagen Polo", "7TAX 1234", "Available", "53.9122", "27.5789", "1 (Поминутный)"],
    ["3", "Tesla Model 3", "7TAX 9900", "InTrip", "53.8950", "27.5401", "2 (Посуточный)"],
    ["4", "Kia Sportage", "7TAX 4455", "InBooking", "53.9201", "27.5110", "1 (Поминутный)"],
    ["5", "Renault Logan", "7TAX 3321", "Available", "53.8820", "27.5680", "1 (Поминутный)"]
]
gx = 295
for h in table_headers:
    draw2.text((gx, 70), h, fill="#1565C0", font=get_font(10, bold=True))
    gx += 90
draw2.line([(280, 90), (960, 90)], fill="#CFD8DC", width=1)

ry = 100
for row in table_rows:
    gx = 295
    for cell in row:
        draw2.text((gx, ry), cell, fill="#263238", font=get_font(9))
        gx += 90
    ry += 22

draw2.rectangle([280, 230, 960, 520], fill="#FAFAFA", outline="#E0E0E0")
draw2.text((295, 245), "Таблицы: users, clients, client_documents, cars, tariffs, bookings, trips, bills", fill="#546E7A", font=get_font(10))
draw2.text((295, 275), "Статус: Запрос успешно выполнен за 14 мс. Возвращено 5 строк.", fill="#2E7D32", font=get_font(10, bold=True))

img2.save(os.path.join(ASSETS_DIR, "fig_2_5_pgadmin.png"))
print("Generated fig_2_5_pgadmin.png")

