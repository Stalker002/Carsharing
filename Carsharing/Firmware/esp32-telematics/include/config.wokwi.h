#pragma once

// Wokwi simulation configuration (used automatically by `[env:wokwi]` when WOKWI_SIM=1).
// Real hardware builds (`[env:esp32dev]`) continue using `config.h` or `config.example.h`.

#define DEVICE_ID "esp32-car-001"
#define CAR_ID "car-001"
#define FIRMWARE_VERSION "0.1.0-wokwi"

// Wokwi virtual Wi-Fi access point (internet + host.wokwi.internal gateway).
#define WIFI_SSID "Wokwi-GUEST"
#define WIFI_PASSWORD ""

// Host computer services are reachable from Wokwi via host.wokwi.internal.
#define MQTT_HOST "host.wokwi.internal"
#define MQTT_PORT 1883
#define MQTT_USERNAME ""
#define MQTT_PASSWORD ""
#define MQTT_USE_TLS 0
#define MQTT_ROOT_CA ""
#define MQTT_BUFFER_SIZE 1536

// Default to HTTP REST mode against local mock/backend TelematicsService on port 5007.
#define TELEMATICS_TRANSPORT_HTTP 1
#define ENABLE_SIM800_TRANSPORT 0
#define TELEMATICS_API_BASE_URL "http://host.wokwi.internal:5007"
#define TELEMATICS_API_USE_WIFI_GATEWAY 0
#define TELEMATICS_API_GATEWAY_PORT 5007
#define TELEMATICS_DEVICE_KEY "esp32-test-001"
#define HTTP_TIMEOUT_MS 5000
#define COMMAND_POLL_INTERVAL_MS 3000UL

#define TELEMETRY_INTERVAL_MS 5000UL
#define HEARTBEAT_INTERVAL_MS 15000UL
#define DIAGNOSTICS_INTERVAL_MS 30000UL
#define NETWORK_RETRY_INTERVAL_MS 3000UL
#define MIN_TELEMETRY_INTERVAL_MS 1000UL
#define MAX_TELEMETRY_INTERVAL_MS 300000UL
#define COMMAND_DEDUP_CACHE_SIZE 8

// UART2 pins for NEO-6M GPS (matches diploma schematic: TX->16, RX->17).
#define GPS_RX_PIN 16
#define GPS_TX_PIN 17
#define GPS_BAUD_RATE 9600
#define ENABLE_GPS 1

// Relays & indicators wired in Wokwi diagram.json (optocoupled active-LOW relays)
#define LOCK_RELAY_PIN 18
#define UNLOCK_RELAY_PIN LOCK_RELAY_PIN
#define ENGINE_RELAY_PIN 23
#define HAZARD_RELAY_PIN 19
#define STATUS_LED_PIN 2
#define RELAY_PULSE_MS 700UL
#define HAZARD_PULSE_MS 700UL
#define RELAY_ACTIVE_LOW 1

// Potentiometer simulates 0..3.3V divider -> 0..36.3V car battery reading.
#define BATTERY_ADC_PIN 34
#define BATTERY_ADC_MULTIPLIER 11.0f
#define ADC_REFERENCE_VOLTAGE 3.3f
#define ADC_MAX_VALUE 4095.0f

// Wokwi does not emulate external CAN/SN65HVD230 bus ACKs; disable TWAI in simulator.
#define ENABLE_CAN 0
#define CAN_TX_PIN 5
#define CAN_RX_PIN 4
#define CAN_SPEED_KBPS 500
#define CAN_SELF_TEST_ENABLED 0
#define CAN_SELF_TEST_INTERVAL_MS 2000UL
#define CAN_SELF_TEST_FRAME_ID 0x100
#define CAN_OBD_POLL_ENABLED 0
#define CAN_OBD_POLL_INTERVAL_MS 1000UL
#define CAN_OBD_REQUEST_ID 0x7DF
#define CAN_OBD_RESPONSE_ID_MIN 0x7E8
#define CAN_OBD_RESPONSE_ID_MAX 0x7EF

#define SIM800_RX_PIN 26
#define SIM800_TX_PIN 27
#define SIM800_BAUD_RATE 9600
#define SIM800_APN "internet.life.com.by"
#define SIM800_GPRS_USER ""
#define SIM800_GPRS_PASSWORD ""

#define ENABLE_OFFLINE_BUFFER 1
#define OFFLINE_BUFFER_MAX_ITEMS 50
#define OFFLINE_FLUSH_INTERVAL_MS 2000UL

// Wokwi interactive test bench controls (compiled only when WOKWI_SIM == 1)
#define WOKWI_GPS_SW_PIN 25
#define WOKWI_LOCK_BTN_PIN 32
#define WOKWI_IGNITION_SW_PIN 33
