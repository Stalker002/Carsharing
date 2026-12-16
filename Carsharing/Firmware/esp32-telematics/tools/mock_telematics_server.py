#!/usr/bin/env python3
"""
Local mock TelematicsService HTTP server for testing ESP32 firmware in Wokwi.
Listens on 0.0.0.0:5007 so Wokwi's Private IoT Gateway (`http://host.wokwi.internal:5007`)
can deliver telemetry, heartbeats, command polls, and ACKs.
"""
import argparse
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
import uuid


EXPECTED_DEVICE_KEY = "esp32-test-001"
pending_lock = threading.Lock()
pending_commands: list[dict] = []


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%H:%M:%S")


def queue_command(command_type: str, payload: dict | None = None) -> dict:
    cmd = {
        "id": f"cmd-{uuid.uuid4().hex[:8]}",
        "type": command_type,
        "payload": payload or {},
    }
    with pending_lock:
        pending_commands.append(cmd)
    return cmd


class TelematicsMockHandler(BaseHTTPRequestHandler):
    server_version = "CarsharingTelematicsMock/1.0"

    def log_message(self, format: str, *args) -> None:
        # Suppress default noisy stderr HTTP logs; print structured output instead.
        return

    def _read_json(self) -> dict | list | None:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b""
        if not raw:
            return None
        try:
            return json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError:
            return None

    def _send_json(self, status: int, body: dict | list) -> None:
        payload = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def _check_device_key(self) -> bool:
        key = self.headers.get("X-Device-Key", "")
        if EXPECTED_DEVICE_KEY and key != EXPECTED_DEVICE_KEY:
            print(f"[{utc_now()}] WARN unauthorized X-Device-Key='{key}'")
            self._send_json(401, {"error": "Invalid X-Device-Key"})
            return False
        return True

    def do_GET(self) -> None:
        if not self._check_device_key():
            return

        if self.path == "/api/telematics/device/commands/pending":
            with pending_lock:
                batch = list(pending_commands)
                pending_commands.clear()
            if batch:
                print(f"[{utc_now()}] -> DELIVERED {len(batch)} command(s): {[c['type'] for c in batch]}")
            self._send_json(200, batch)
            return

        if self.path == "/health":
            self._send_json(200, {"status": "ok"})
            return

        self._send_json(404, {"error": f"Unknown GET path {self.path}"})

    def do_POST(self) -> None:
        if not self._check_device_key():
            return

        data = self._read_json()

        if self.path == "/api/telematics/ingest/http":
            print(f"[{utc_now()}] TELEMETRY {json.dumps(data, ensure_ascii=False)}")
            self._send_json(200, {"accepted": True})
            return

        if self.path == "/api/telematics/heartbeat":
            print(f"[{utc_now()}] HEARTBEAT {json.dumps(data, ensure_ascii=False)}")
            self._send_json(200, {"accepted": True})
            return

        if self.path.startswith("/api/telematics/device/commands/") and self.path.endswith("/ack"):
            parts = self.path.split("/")
            cmd_id = parts[5] if len(parts) >= 7 else "unknown"
            print(f"[{utc_now()}] ACK command={cmd_id} payload={json.dumps(data, ensure_ascii=False)}")
            self._send_json(200, {"acknowledged": True})
            return

        self._send_json(404, {"error": f"Unknown POST path {self.path}"})


def interactive_console(server: ThreadingHTTPServer) -> None:
    help_text = (
        "\nMock TelematicsService commands:\n"
        "  open         -> OpenLock (pulse GPIO 18)\n"
        "  close        -> CloseLock (pulse GPIO 18)\n"
        "  engine_on    -> EnableEngine (GPIO 23 HIGH)\n"
        "  engine_off   -> DisableEngine (GPIO 23 LOW)\n"
        "  interval <s> -> SetTelemetryInterval (seconds)\n"
        "  state        -> GetState\n"
        "  ping         -> Ping\n"
        "  diag         -> RequestDiagnostics\n"
        "  reboot       -> RebootDevice\n"
        "  quit         -> Stop server\n"
    )
    print(help_text)
    while True:
        try:
            raw = input().strip()
        except EOFError:
            break
        if not raw:
            continue

        parts = raw.split()
        cmd = parts[0].lower()
        if cmd == "help":
            print(help_text)
        elif cmd == "open":
            c = queue_command("OpenLock")
            print(f"[{utc_now()}] Queued {c}")
        elif cmd == "close":
            c = queue_command("CloseLock")
            print(f"[{utc_now()}] Queued {c}")
        elif cmd == "engine_on":
            c = queue_command("EnableEngine")
            print(f"[{utc_now()}] Queued {c}")
        elif cmd == "engine_off":
            c = queue_command("DisableEngine")
            print(f"[{utc_now()}] Queued {c}")
        elif cmd == "interval" and len(parts) == 2 and parts[1].isdigit():
            c = queue_command("SetTelemetryInterval", {"intervalSeconds": int(parts[1])})
            print(f"[{utc_now()}] Queued {c}")
        elif cmd == "state":
            c = queue_command("GetState")
            print(f"[{utc_now()}] Queued {c}")
        elif cmd == "ping":
            c = queue_command("Ping")
            print(f"[{utc_now()}] Queued {c}")
        elif cmd == "diag":
            c = queue_command("RequestDiagnostics")
            print(f"[{utc_now()}] Queued {c}")
        elif cmd == "reboot":
            c = queue_command("RebootDevice")
            print(f"[{utc_now()}] Queued {c}")
        elif cmd == "quit":
            server.shutdown()
            break
        else:
            print(f"Unknown command '{raw}'. Type 'help'.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Mock TelematicsService HTTP server for Wokwi ESP32 testing.")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=5007)
    parser.add_argument("--device-key", default="esp32-test-001")
    args = parser.parse_args()

    global EXPECTED_DEVICE_KEY
    EXPECTED_DEVICE_KEY = args.device_key

    server = ThreadingHTTPServer((args.host, args.port), TelematicsMockHandler)
    print(f"Mock TelematicsService listening on http://{args.host}:{args.port} (X-Device-Key={EXPECTED_DEVICE_KEY})")
    print("Wokwi ESP32 connects via http://host.wokwi.internal:5007")

    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    try:
        interactive_console(server)
    except KeyboardInterrupt:
        server.shutdown()


if __name__ == "__main__":
    main()
