#pragma once

#include "AppConfig.h"
#include "DeviceState.h"

namespace Telematics {

class AppController;
class GpsService;
class VehicleIo;

#if WOKWI_SIM
class WokwiHarness {
public:
    void begin(VehicleState& vehicle);
    void update(AppController& app, GpsService& gps, VehicleIo& io, VehicleState& vehicle);

private:
    bool gpsSimActive_ = true;
    int lastGpsSwitch_ = -1;
    int lastIgnSwitch_ = -1;
    int lastLockBtn_ = HIGH;
    unsigned long lastLockDebounceAt_ = 0;
    unsigned long lastNmeaFeedAt_ = 0;
    double simLat_ = 53.9023;
    double simLon_ = 27.5619;
    String serialBuffer_;

    void pollSwitches(GpsService& gps, VehicleIo& io, VehicleState& vehicle);
    void pollSerial(AppController& app, GpsService& gps, VehicleIo& io, VehicleState& vehicle);
    void handleCommandLine(const String& line, AppController& app, GpsService& gps, VehicleIo& io, VehicleState& vehicle);
    void feedSimulatedNmea(GpsService& gps, const VehicleState& vehicle);
    void sendNmeaSentence(GpsService& gps, const char* body);
    void printHelp();
};
#endif

}
