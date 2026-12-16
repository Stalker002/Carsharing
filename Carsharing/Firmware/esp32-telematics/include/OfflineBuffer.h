#pragma once

#include <Arduino.h>
#include <vector>
#include "AppConfig.h"

namespace Telematics {

/**
 * Crash-safe FIFO telemetry packet queue persisted on LittleFS when HTTP connectivity is unavailable.
 */
class OfflineBuffer {
public:
    bool begin();
    bool enqueue(const String& payload);
    bool peekOldest(String& payload);
    bool popOldest();
    void clear();

    size_t size() const { return ids_.size(); }
    bool isEmpty() const { return ids_.empty(); }
    bool isReady() const { return ready_; }

private:
    bool ready_ = false;
    uint32_t nextId_ = 1;
    std::vector<uint32_t> ids_;

    static String packetPath(uint32_t id);
};

}
