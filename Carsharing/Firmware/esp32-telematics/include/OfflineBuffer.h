#pragma once

#include <Arduino.h>
#include <deque>
#include <vector>
#include "AppConfig.h"

namespace Telematics {

/**
 * Crash-safe FIFO telemetry packet queue persisted on LittleFS (with automatic RAM ring fallback when no flash partition is mounted).
 */
class OfflineBuffer {
public:
    bool begin();
    bool enqueue(const String& payload);
    bool peekOldest(String& payload);
    bool popOldest();
    void clear();

    size_t size() const { return useRamFallback_ ? ramQueue_.size() : ids_.size(); }
    bool isEmpty() const { return useRamFallback_ ? ramQueue_.empty() : ids_.empty(); }
    bool isReady() const { return ready_; }

private:
    bool ready_ = false;
    bool useRamFallback_ = false;
    uint32_t nextId_ = 1;
    std::vector<uint32_t> ids_;
    std::deque<String> ramQueue_;

    static String packetPath(uint32_t id);
};

}
