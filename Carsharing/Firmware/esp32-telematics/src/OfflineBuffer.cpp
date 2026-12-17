#include "OfflineBuffer.h"

#if ENABLE_OFFLINE_BUFFER
#include <LittleFS.h>
#include <esp_partition.h>
#include <algorithm>
#include <cstdio>
#endif

namespace Telematics {

String OfflineBuffer::packetPath(uint32_t id) {
    char path[32];
    snprintf(path, sizeof(path), "/telq/%08lu.json", static_cast<unsigned long>(id));
    return String(path);
}

bool OfflineBuffer::begin() {
#if !ENABLE_OFFLINE_BUFFER
    ready_ = false;
    useRamFallback_ = false;
    ids_.clear();
    ramQueue_.clear();
    return false;
#else
    ids_.clear();
    ramQueue_.clear();
    nextId_ = 1;
    useRamFallback_ = false;

    if (esp_partition_find_first(ESP_PARTITION_TYPE_DATA, ESP_PARTITION_SUBTYPE_DATA_SPIFFS, nullptr) == nullptr || !LittleFS.begin(true)) {
        useRamFallback_ = true;
        ready_ = true;
        Serial.printf("OfflineBuffer: LittleFS unavailable, using RAM fallback (max=%u)\n",
            static_cast<unsigned>(OFFLINE_BUFFER_MAX_ITEMS));
        return true;
    }

    if (!LittleFS.exists("/telq")) {
        LittleFS.mkdir("/telq");
    }

    File dir = LittleFS.open("/telq");
    if (!dir || !dir.isDirectory()) {
        useRamFallback_ = true;
        ready_ = true;
        Serial.printf("OfflineBuffer: /telq unavailable, using RAM fallback (max=%u)\n",
            static_cast<unsigned>(OFFLINE_BUFFER_MAX_ITEMS));
        return true;
    }

    while (File entry = dir.openNextFile()) {
        if (!entry.isDirectory()) {
            const String name = entry.name();
            const int slashPos = name.lastIndexOf('/');
            const String baseName = slashPos >= 0 ? name.substring(slashPos + 1) : name;
            unsigned long parsedId = 0;
            if (sscanf(baseName.c_str(), "%lu.json", &parsedId) == 1 && parsedId > 0) {
                ids_.push_back(static_cast<uint32_t>(parsedId));
            }
        }
        entry.close();
    }
    dir.close();

    std::sort(ids_.begin(), ids_.end());
    if (!ids_.empty()) {
        nextId_ = ids_.back() + 1;
    }

    ready_ = true;
    Serial.printf("OfflineBuffer ready on LittleFS (queued=%u max=%u)\n",
        static_cast<unsigned>(ids_.size()),
        static_cast<unsigned>(OFFLINE_BUFFER_MAX_ITEMS));
    return true;
#endif
}

bool OfflineBuffer::enqueue(const String& payload) {
#if !ENABLE_OFFLINE_BUFFER
    (void)payload;
    return false;
#else
    if (!ready_ || payload.length() == 0) {
        return false;
    }

    if (useRamFallback_) {
        while (ramQueue_.size() >= OFFLINE_BUFFER_MAX_ITEMS) {
            ramQueue_.pop_front();
        }
        ramQueue_.push_back(payload);
        Serial.printf("OfflineBuffer(RAM) queued packet (count=%u)\n",
            static_cast<unsigned>(ramQueue_.size()));
        return true;
    }

    while (ids_.size() >= OFFLINE_BUFFER_MAX_ITEMS) {
        const uint32_t droppedId = ids_.front();
        LittleFS.remove(packetPath(droppedId));
        ids_.erase(ids_.begin());
        Serial.printf("OfflineBuffer full: dropped oldest packet id=%lu\n", static_cast<unsigned long>(droppedId));
    }

    const uint32_t id = nextId_++;
    const String path = packetPath(id);
    File file = LittleFS.open(path, FILE_WRITE);
    if (!file) {
        Serial.printf("OfflineBuffer: failed to open %s for write\n", path.c_str());
        return false;
    }

    const size_t written = file.print(payload);
    file.close();

    if (written != payload.length()) {
        LittleFS.remove(path);
        Serial.printf("OfflineBuffer: incomplete write for %s\n", path.c_str());
        return false;
    }

    ids_.push_back(id);
    Serial.printf("OfflineBuffer queued packet id=%lu (count=%u)\n",
        static_cast<unsigned long>(id),
        static_cast<unsigned>(ids_.size()));
    return true;
#endif
}

bool OfflineBuffer::peekOldest(String& payload) {
#if !ENABLE_OFFLINE_BUFFER
    (void)payload;
    return false;
#else
    if (!ready_) {
        return false;
    }

    if (useRamFallback_) {
        if (ramQueue_.empty()) {
            return false;
        }
        payload = ramQueue_.front();
        return true;
    }

    while (!ids_.empty()) {
        const String path = packetPath(ids_.front());
        File file = LittleFS.open(path, FILE_READ);
        if (!file) {
            ids_.erase(ids_.begin());
            continue;
        }

        payload = file.readString();
        file.close();

        if (payload.length() == 0) {
            LittleFS.remove(path);
            ids_.erase(ids_.begin());
            continue;
        }

        return true;
    }

    return false;
#endif
}

bool OfflineBuffer::popOldest() {
#if !ENABLE_OFFLINE_BUFFER
    return false;
#else
    if (!ready_) {
        return false;
    }

    if (useRamFallback_) {
        if (ramQueue_.empty()) {
            return false;
        }
        ramQueue_.pop_front();
        return true;
    }

    if (ids_.empty()) {
        return false;
    }

    const uint32_t id = ids_.front();
    LittleFS.remove(packetPath(id));
    ids_.erase(ids_.begin());
    return true;
#endif
}

void OfflineBuffer::clear() {
#if ENABLE_OFFLINE_BUFFER
    if (!ready_) {
        return;
    }

    if (useRamFallback_) {
        ramQueue_.clear();
        Serial.println("OfflineBuffer(RAM) cleared");
        return;
    }

    for (const uint32_t id : ids_) {
        LittleFS.remove(packetPath(id));
    }
    ids_.clear();
    nextId_ = 1;
    Serial.println("OfflineBuffer cleared");
#endif
}

}
