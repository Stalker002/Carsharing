#include "VehicleIo.h"
#include "AppConfig.h"

namespace Telematics {

void VehicleIo::begin() {
    configureRelay(lockRelay_, LOCK_RELAY_PIN);
    if (UNLOCK_RELAY_PIN == LOCK_RELAY_PIN) {
        unlockRelay_.pin = UNLOCK_RELAY_PIN;
        unlockRelay_.active = false;
        unlockRelay_.stopAt = 0;
    } else {
        configureRelay(unlockRelay_, UNLOCK_RELAY_PIN);
    }
    configureRelay(hazardRelay_, HAZARD_RELAY_PIN);

    // Engine relay is latched (not pulsed), so configure its pin directly.
    if (ENGINE_RELAY_PIN >= 0) {
        setRelay(ENGINE_RELAY_PIN, false);
        pinMode(ENGINE_RELAY_PIN, OUTPUT);
        setRelay(ENGINE_RELAY_PIN, false);
    }

    pinMode(STATUS_LED_PIN, OUTPUT);
    pinMode(BATTERY_ADC_PIN, INPUT);
    analogSetPinAttenuation(BATTERY_ADC_PIN, ADC_11db);

    digitalWrite(STATUS_LED_PIN, LOW);
}

void VehicleIo::update() {
    updatePulse(lockRelay_);
    updatePulse(unlockRelay_);
    updatePulse(hazardRelay_);
}

void VehicleIo::lockDoors(VehicleState& state) {
    startPulse(lockRelay_, RELAY_PULSE_MS, &unlockRelay_);
    pulseHazard();
    state.doorsLocked = true;
}

void VehicleIo::unlockDoors(VehicleState& state) {
    startPulse(unlockRelay_, RELAY_PULSE_MS, &lockRelay_);
    pulseHazard();
    state.doorsLocked = false;
}

void VehicleIo::enableEngine(VehicleState& state) {
    setRelay(ENGINE_RELAY_PIN, true);
    state.engineEnabled = ENGINE_RELAY_PIN >= 0;
}

void VehicleIo::disableEngine(VehicleState& state) {
    setRelay(ENGINE_RELAY_PIN, false);
    state.engineEnabled = false;
}

void VehicleIo::setHazard(bool enabled) {
    hazardRelay_.active = false;
    setRelay(HAZARD_RELAY_PIN, enabled);
}

void VehicleIo::pulseHazard() {
    startPulse(hazardRelay_, HAZARD_PULSE_MS);
}

void VehicleIo::configureRelay(RelayPulse& relay, int8_t pin) {
    relay.pin = pin;
    relay.active = false;
    relay.stopAt = 0;
    if (pin < 0) {
        return;
    }
    // Pre-load the inactive logic level before enabling OUTPUT to avoid a boot glitch on active-LOW opto-relays.
    setRelay(pin, false);
    pinMode(pin, OUTPUT);
    setRelay(pin, false);
}

void VehicleIo::setRelay(int8_t pin, bool enabled) {
    if (pin < 0) {
        return;
    }
    const uint8_t activeLevel = RELAY_ACTIVE_LOW ? LOW : HIGH;
    const uint8_t inactiveLevel = RELAY_ACTIVE_LOW ? HIGH : LOW;
    digitalWrite(pin, enabled ? activeLevel : inactiveLevel);
}

void VehicleIo::startPulse(RelayPulse& relay, unsigned long durationMs, RelayPulse* opposite) {
    if (opposite != nullptr) {
        setRelay(opposite->pin, false);
        opposite->active = false;
    }

    if (relay.pin < 0) {
        return;
    }

    setRelay(relay.pin, true);
    relay.active = true;
    relay.stopAt = millis() + durationMs;
}

void VehicleIo::updatePulse(RelayPulse& relay) {
    if (!relay.active) {
        return;
    }

    if (static_cast<long>(millis() - relay.stopAt) >= 0) {
        setRelay(relay.pin, false);
        relay.active = false;
    }
}

}
