# Тестирование ESP32 телематики в Wokwi

В проект добавлена полная среда симуляции **Wokwi for VS Code** (без изменения логики боевой прошивки `[env:esp32dev]`).

## Что добавлено

- `platformio.ini` — добавлено окружение `[env:wokwi]` с флагом `-D WOKWI_SIM=1`.
- `include/config.wokwi.h` — конфигурация для Wokwi (`Wokwi-GUEST`, `http://host.wokwi.internal:5007`, `ENGINE_RELAY_PIN = 23`, `RELAY_ACTIVE_LOW = 1`, `ENABLE_CAN = 0`, распиновка по схеме диплома: `GPS 16/17`, `SIM800 26/27`, `CAN 4/5`).
- `wokwi.toml` — указывает на `.pio/build/wokwi/firmware.bin`, `.pio/build/wokwi/firmware.elf` и регистрирует 11 custom-чипов из папки `chips/` (`neo6m`, `sim800l`, `sn65hvd230`, `obd2`, `car_power`, `lm2596`, `tp4056`, `bat18650`, `powerpath`, `bs01`, `cap1000`).
- `diagram.json` — полная электрическая схема дипломного устройства на базе `board-esp32-devkit-c-v4` со всеми узлами питания, связи и телеметрии.
- `chips/` — Wokwi custom chips (`.chip.json` + `.chip.wasm`); `neo6m` передаёт реальный NMEA UART (`$GPRMC` / `$GPGGA`, 9600 бод) на `GPIO 16/17`, а `sim800l` отвечает `OK` по UART (`GPIO 26/27`).
- `include/WokwiHarness.h`, `src/WokwiHarness.cpp` — тестовый стенд Wokwi (активен только при `WOKWI_SIM == 1`): автоматически уступает аппаратному UART-потоку `chip-neo6m` (а если фикс отключён в чипе, служит fallback-источником NMEA), считывает физические переключатели стенда и даёт консольные команды в Serial Monitor.
- `tools/mock_telematics_server.py` — локальный mock-сервер `TelematicsService` на порту `5007` для сквозного тестирования HTTP-телеметрии, heartbeat и очереди команд.

## Схема подключений (`diagram.json`)

| Элемент в Wokwi | Пин ESP32 | Назначение |
| --- | --- | --- |
| `led_status` (зеленый) + 220 Ом | `GPIO 2` | Индикатор `Online` (`STATUS_LED_PIN`) |
| `relay_lock` (active-LOW) + синий LED | `GPIO 18` | Реле центрального замка (`LOCK_RELAY_PIN`, импульс 700 мс) |
| `relay_hazard` (active-LOW) + желтый LED | `GPIO 19` | Реле аварийной сигнализации (`HAZARD_RELAY_PIN`, мигает 700 мс при lock/unlock) |
| `relay_engine` (active-LOW) + красный LED | `GPIO 23` | Реле блокировки двигателя (`ENGINE_RELAY_PIN`) |
| `gps_neo6m` (`chip-neo6m`) | `GPIO 16 / 17` | GPS-модуль `NEO-6M` (`UART2`, 9600 бод, NMEA `$GPRMC/$GPGGA`, слайдер `fix`) |
| `gsm_sim800l` (`chip-sim800l`) + `cap1000` | `GPIO 26 / 27` | GSM/GPRS-модем `SIM800L` (9600 бод, конденсатор `1000 мкФ`) |
| `can_sn65hvd230` + `obd2` | `GPIO 4 / 5` | CAN-трансивер `SN65HVD230` (`CRX/CTX`) и шина `OBD-II` (`CANH/CANL`) |
| `car_power` → `lm2596` → `tp4056` + `bat18650` → `powerpath` → `bs01` | `5V` | Цепь резервного питания диплома (`+12 В / Fuse 2A`, `12В→5В`, `Li-Ion 18650`, `1N5822 + P-MOSFET`, `CKCS BS01`) |
| `r_div_100k` / `r_div_10k` + `pot_battery` | `GPIO 34` | Делитель АКБ `100 кОм / 10 кОм` (`0..36.3 В`) и ручная симуляция АЦП (`BATTERY_ADC_PIN`) |
| `sw_ignition` | `GPIO 33` | Тумблер зажигания (только Wokwi-стенд) |
| `sw_gps` | `GPIO 25` | Тумблер эмуляции GPS NMEA (только Wokwi-стенд) |
| `btn_lock` | `GPIO 32` | Кнопка ручного теста ЦЗ (только Wokwi-стенд) |
| `logic1` (`D0..D7`) | `16,17,4,5,18,19,23,2` | Логический анализатор сигналов UART/CAN/GPIO |

## Как запустить тестирование

### 1. Сборка прошивки под Wokwi

```powershell
cd D:\Carsharing\Carsharing\Firmware\esp32-telematics
& "$env:USERPROFILE\.platformio\penv\Scripts\pio.exe" run -e wokwi
```

### 2. Запуск `TelematicsService` (реальный микросервис или mock-сервер)

**Вариант А — реальный 4-слойный .NET микросервис (`D:\CarsharingMicroservices`):**

```powershell
# Автономный режим для Wokwi (без Docker/PostgreSQL/RabbitMQ, с тестовым ключом esp32-test-001):
dotnet run --project D:\CarsharingMicroservices\Services\TelematicsService\TelematicsService.Api\TelematicsService.Api.csproj --launch-profile http-inmemory

# Либо полный Docker-режим (PostgreSQL carsharing_telematics + RabbitMQ):
cd D:\CarsharingMicroservices; docker compose up --build -d postgres rabbitmq telematics-service
```

Сервис слушает `http://0.0.0.0:5007` (доступен для Wokwi по `http://host.wokwi.internal:5007`). В профиле `http-inmemory` автоматически создаётся тестовое устройство с ключом `X-Device-Key: esp32-test-001`. Узнать `deviceId` и поставить команду `OpenLock`/`CloseLock` можно так:

```powershell
$id = (Invoke-RestMethod http://localhost:5007/api/telematics/devices)[0].id
Invoke-RestMethod -Method Post -Uri "http://localhost:5007/api/telematics/devices/$id/commands" -ContentType "application/json" -Body '{"type":"OpenLock","payload":{}}'
```

**Вариант Б — легкий консольный mock-сервер без .NET:**

```powershell
python D:\Carsharing\Carsharing\Firmware\esp32-telematics\tools\mock_telematics_server.py
```

В консоли mock-сервера доступны команды: `open`, `close`, `engine_on`, `engine_off`, `interval 5`, `state`, `ping`, `diag`, `reboot`.

### 3. Запуск симуляции Wokwi в VS Code

1. Откройте папку `D:\Carsharing\Carsharing\Firmware\esp32-telematics` в VS Code (у вас уже установлено расширение `wokwi.wokwi-vscode`).
2. Откройте `diagram.json`, чтобы посмотреть схему, или нажмите `F1` → **`Wokwi: Start Simulator`**.
3. После старта:
   - покрутите потенциометр `pot_battery` (изменится `batteryVoltage`);
   - переключайте `sw_ignition` (включает/выключает зажигание и скорость);
   - переключайте `sw_gps` (включает/выключает NMEA-поток в `TinyGPSPlus`, проверка `fix` и `stale`);
   - нажмите синюю кнопку `LOCK/UNLOCK` или отправьте `open` / `close` из Serial Monitor либо `mock_telematics_server.py` и наблюдайте срабатывание `relay_lock` на 700 мс;
   - проверьте офлайн-буфер LittleFS: введите `offline test` (поставит пакет в очередь), `offline` (покажет размер) и `offline flush` (либо оставьте запущенным — очередь дошлётся автоматически каждые 2 с при активном `TelematicsService`).

### Команды в Wokwi Serial Monitor

```text
help | status | open | close | engine on | engine off | hazard on | hazard off | gps on | gps off | can <spd> <fuel> <ign> | send | offline [test|flush|clear] | reboot
```
