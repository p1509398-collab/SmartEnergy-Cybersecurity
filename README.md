# SmartEnergy IoT Demo (prototype)
Repository contents: a minimal, runnable prototype that simulates an IoT sensor sending telemetry to a Mosquitto MQTT broker (Edge → Fog), shows TLS setup helper, and a Processor that consumes and stores data.

## Components
- `docker-compose.yml` — runs Mosquitto (MQTT broker), Sensor (simulator) and Processor (consumer).
- `mosquitto/` — Mosquitto config and certs helper script.
- `sensor/` — Python sensor simulator (publishes telemetry).
- `processor/` — Python processor (subscribes, validates, stores in SQLite).
- `gen_certs.sh` — helper to generate self-signed CA/server/client certificates (for development only).

## Quick start (development)
1. Ensure Docker & docker-compose are installed.
2. Generate TLS certificates (optional but recommended):
   ```bash
   cd mosquitto
   chmod +x gen_certs.sh
   ./gen_certs.sh
   cd ..
   ```
   This creates `mosquitto/certs/` with CA, server, and client certs.
3. Start services:
   ```bash
   docker-compose up --build
   ```
4. Sensor will publish telemetry to `smartenergy/sensor1/data` every 1s.
   Processor subscribes and stores messages into `processor/data/telemetry.db`.

## Notes
- This is a demo/proof-of-concept for coursework. **Do not** use the self-signed certificates in production.
- TLS is enabled in docker-compose; if you skip generating certs, adjust `docker-compose.yml` to disable TLS or mount real certs.
- The sensor supports env `ANOMALY_RATE` (0..1) to inject random anomalies.

## Files of interest
- `sensor/sensor.py` — publishes JSON messages with id, ts, and payload.
- `processor/processor.py` — receives messages, validates schema/hash/timestamp, stores to SQLite and logs anomalies.
- `mosquitto/mosquitto.conf` — broker config (listens on 8883 with TLS).
