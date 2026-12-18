#include "WokwiHarness.h"

#if WOKWI_SIM
#include <Arduino.h>
#include <cmath>
#include <cstdio>
#include "AppController.h"
#include "GpsService.h"
#include "VehicleIo.h"

namespace Telematics {

void WokwiHarness::begin(VehicleState& vehicle) {
    pinMode(WOKWI_IGNITION_SW_PIN, INPUT);
    pinMode(WOKWI_GPS_SW_PIN, INPUT);
    pinMode(WOKWI_LOCK_BTN_PIN, INPUT_PULLUP);

    lastIgnSwitch_ = digitalRead(WOKWI_IGNITION_SW_PIN);
    vehicle.ignitionOn = (lastIgnSwitch_ == HIGH);
    vehicle.fuelPercent = 73.0f;
    vehicle.canSpeedKmh = vehicle.ignitionOn ? 42.0f : 0.0f;

    lastGpsSwitch_ = digitalRead(WOKWI_GPS_SW_PIN);
    gpsSimActive_ = (lastGpsSwitch_ == HIGH);

    Serial.println();
    Serial.println("=== Wokwi CarShare ESP32 Test Harness ===");
    Serial.printf("Pins: Lock=%d Hazard=%d Engine=%d StatusLED=%d BatADC=%d\n",
        LOCK_RELAY_PIN, HAZARD_RELAY_PIN, ENGINE_RELAY_PIN, STATUS_LED_PIN, BATTERY_ADC_PIN);
    Serial.printf("Bench: IgnSW=%d GpsSW=%d LockBTN=%d\n",
        WOKWI_IGNITION_SW_PIN, WOKWI_GPS_SW_PIN, WOKWI_LOCK_BTN_PIN);
    printHelp();
}

void WokwiHarness::update(AppController& app, GpsService& gps, VehicleIo& io, VehicleState& vehicle) {
    pollSwitches(gps, io, vehicle);
    pollSerial(app, gps, io, vehicle);
    gps.setWokwiStreamEnabled(gpsSimActive_);

    const unsigned long now = millis();
    if (gpsSimActive_ && !gps.hasHardwareUartActivity() && now - lastNmeaFeedAt_ >= 1000UL) {
        lastNmeaFeedAt_ = now;
        feedSimulatedNmea(gps, vehicle);
    }
}

void WokwiHarness::pollSwitches(GpsService& gps, VehicleIo& io, VehicleState& vehicle) {
    (void)gps;

    const int ignState = digitalRead(WOKWI_IGNITION_SW_PIN);
    if (ignState != lastIgnSwitch_) {
        lastIgnSwitch_ = ignState;
        vehicle.ignitionOn = (ignState == HIGH);
        if (!vehicle.ignitionOn) {
            vehicle.canSpeedKmh = 0.0f;
            vehicle.engineRpm = 0.0f;
        } else if (isnan(vehicle.canSpeedKmh) || vehicle.canSpeedKmh <= 0.0f) {
            vehicle.canSpeedKmh = 42.0f;
            vehicle.engineRpm = 1850.0f;
        }
        Serial.printf("[WOKWI] Ignition switch -> %s (speed=%.1f km/h)\n",
            vehicle.ignitionOn ? "ON" : "OFF",
            vehicle.canSpeedKmh);
    }

    const int gpsSwState = digitalRead(WOKWI_GPS_SW_PIN);
    if (gpsSwState != lastGpsSwitch_) {
        lastGpsSwitch_ = gpsSwState;
        gpsSimActive_ = (gpsSwState == HIGH);
        gps.setWokwiStreamEnabled(gpsSimActive_);
        Serial.printf("[WOKWI] GPS fix stream -> %s\n", gpsSimActive_ ? "ON" : "OFF");
    }

    const int btnState = digitalRead(WOKWI_LOCK_BTN_PIN);
    const unsigned long now = millis();
    if (btnState != lastLockBtn_ && (now - lastLockDebounceAt_ >= 60UL)) {
        lastLockDebounceAt_ = now;
        lastLockBtn_ = btnState;
        if (btnState == LOW) {
            if (vehicle.doorsLocked) {
                io.unlockDoors(vehicle);
            } else {
                io.lockDoors(vehicle);
            }
            Serial.printf("[WOKWI] Manual lock button -> doorsLocked=%s (700ms relay pulse)\n",
                vehicle.doorsLocked ? "true" : "false");
        }
    }
}

void WokwiHarness::pollSerial(AppController& app, GpsService& gps, VehicleIo& io, VehicleState& vehicle) {
    while (Serial.available() > 0) {
        const char c = static_cast<char>(Serial.read());
        if (c == '\r') {
            continue;
        }
        if (c == '\n') {
            serialBuffer_.trim();
            if (serialBuffer_.length() > 0) {
                handleCommandLine(serialBuffer_, app, gps, io, vehicle);
            }
            serialBuffer_ = "";
        } else if (serialBuffer_.length() < 160) {
            serialBuffer_ += c;
        }
    }
}

void WokwiHarness::handleCommandLine(const String& line, AppController& app, GpsService& gps, VehicleIo& io, VehicleState& vehicle) {
    if (line == "help") {
        printHelp();
    } else if (line == "status") {
        app.printWokwiStatus();
    } else if (line == "open" || line == "unlock") {
        io.unlockDoors(vehicle);
        Serial.println("[WOKWI] Doors UNLOCKED (pulse triggered)");
    } else if (line == "close" || line == "lock") {
        io.lockDoors(vehicle);
        Serial.println("[WOKWI] Doors LOCKED (pulse triggered)");
    } else if (line == "engine on") {
        io.enableEngine(vehicle);
        Serial.printf("[WOKWI] Engine ENABLED (engineEnabled=%s)\n", vehicle.engineEnabled ? "true" : "false");
    } else if (line == "engine off") {
        io.disableEngine(vehicle);
        Serial.printf("[WOKWI] Engine DISABLED (engineEnabled=%s)\n", vehicle.engineEnabled ? "true" : "false");
    } else if (line == "hazard on") {
        io.setHazard(true);
        Serial.println("[WOKWI] Hazard relay ON");
    } else if (line == "hazard off") {
        io.setHazard(false);
        Serial.println("[WOKWI] Hazard relay OFF");
    } else if (line == "gps on") {
        gpsSimActive_ = true;
        gps.setWokwiStreamEnabled(true);
        Serial.println("[WOKWI] GPS NMEA stream ON");
    } else if (line == "gps off") {
        gpsSimActive_ = false;
        gps.setWokwiStreamEnabled(false);
        Serial.println("[WOKWI] GPS NMEA stream OFF");
    } else if (line.startsWith("can ")) {
        float speed = 0.0f;
        float fuel = 50.0f;
        int ign = 1;
        if (sscanf(line.c_str() + 4, "%f %f %d", &speed, &fuel, &ign) >= 2) {
            vehicle.canSpeedKmh = speed;
            vehicle.fuelPercent = fuel;
            vehicle.ignitionOn = (ign != 0);
            Serial.printf("[WOKWI] CAN mock set: speed=%.1f fuel=%.1f%% ignition=%s\n",
                vehicle.canSpeedKmh, vehicle.fuelPercent, vehicle.ignitionOn ? "ON" : "OFF");
        } else {
            Serial.println("[WOKWI] Usage: can <speedKmh> <fuelPercent> <ign 0|1>");
        }
    } else if (line.startsWith("nmea ")) {
        const String raw = line.substring(5);
        for (size_t i = 0; i < raw.length(); ++i) {
            gps.feedChar(raw[i]);
        }
        gps.feedChar('\r');
        gps.feedChar('\n');
        Serial.println("[WOKWI] Custom NMEA sentence fed to TinyGPSPlus");
    } else if (line == "send") {
        app.triggerWokwiTelemetry();
    } else if (line == "offline") {
        Serial.printf("[WOKWI] Offline queue size=%u\n", static_cast<unsigned>(app.offlineQueueCount()));
    } else if (line == "offline test") {
        app.enqueueWokwiOfflineTest();
    } else if (line == "offline flush") {
        app.flushWokwiOffline();
    } else if (line == "offline clear") {
        app.clearWokwiOffline();
    } else if (line == "reboot") {
        Serial.println("[WOKWI] Rebooting ESP32...");
        delay(100);
        ESP.restart();
    } else {
        Serial.printf("[WOKWI] Unknown command: '%s'. Type 'help'.\n", line.c_str());
    }
}

void WokwiHarness::feedSimulatedNmea(GpsService& gps, const VehicleState& vehicle) {
    if (vehicle.ignitionOn && !isnan(vehicle.canSpeedKmh) && vehicle.canSpeedKmh > 1.0f) {
        simLat_ += 0.00005;
        simLon_ += 0.00007;
    }

    const int latDeg = static_cast<int>(simLat_);
    const double latMin = (simLat_ - latDeg) * 60.0;
    const int lonDeg = static_cast<int>(simLon_);
    const double lonMin = (simLon_ - lonDeg) * 60.0;

    const unsigned long totalSec = millis() / 1000UL;
    const int hh = static_cast<int>((12 + (totalSec / 3600UL)) % 24);
    const int mm = static_cast<int>((totalSec / 60UL) % 60);
    const int ss = static_cast<int>(totalSec % 60);

    const float speedKnots = (!isnan(vehicle.canSpeedKmh) && vehicle.ignitionOn)
        ? (vehicle.canSpeedKmh / 1.852f)
        : 0.0f;

    char rmc[112];
    snprintf(rmc, sizeof(rmc),
        "GPRMC,%02d%02d%02d.00,A,%02d%07.4f,N,%03d%07.4f,E,%.2f,45.0,131226,,,A",
        hh, mm, ss, latDeg, latMin, lonDeg, lonMin, speedKnots);
    sendNmeaSentence(gps, rmc);

    char gga[112];
    snprintf(gga, sizeof(gga),
        "GPGGA,%02d%02d%02d.00,%02d%07.4f,N,%03d%07.4f,E,1,09,1.2,215.4,M,26.0,M,,",
        hh, mm, ss, latDeg, latMin, lonDeg, lonMin);
    sendNmeaSentence(gps, gga);
}

void WokwiHarness::sendNmeaSentence(GpsService& gps, const char* body) {
    uint8_t checksum = 0;
    gps.feedChar('$');
    for (const char* p = body; *p != '\0'; ++p) {
        checksum ^= static_cast<uint8_t>(*p);
        gps.feedChar(*p);
    }
    char tail[8];
    snprintf(tail, sizeof(tail), "*%02X\r\n", checksum);
    for (const char* p = tail; *p != '\0'; ++p) {
        gps.feedChar(*p);
    }
}

void WokwiHarness::printHelp() {
    Serial.println("Commands: help | status | open | close | engine on | engine off | hazard on | hazard off | gps on | gps off | can <spd> <fuel> <ign> | send | offline [test|flush|clear] | reboot");
}

}
#endif
