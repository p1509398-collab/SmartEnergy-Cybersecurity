import os
import time
import json
import random
import hashlib
from datetime import datetime, timezone
import ssl
import paho.mqtt.client as mqtt

BROKER = os.getenv('MQTT_BROKER', 'mosquitto')
PORT = int(os.getenv('MQTT_PORT', '8883'))
TOPIC = os.getenv('MQTT_TOPIC', 'smartenergy/sensor1/data')
CLIENT_ID = os.getenv('CLIENT_ID', 'sensor1')
ANOMALY_RATE = float(os.getenv('ANOMALY_RATE', '0.0'))

# Use TLS certs from mounted path
CA = '/mosquitto/certs/ca.crt'
CLIENT_CERT = '/mosquitto/certs/client.crt'
CLIENT_KEY = '/mosquitto/certs/client.key'

def create_payload(seq):
    # normal telemetry
    base_voltage = 220 + 5 * (0.5 - random.random())
    base_current = 5 + 1 * (0.5 - random.random())
    temp = 40 + 2 * (0.5 - random.random())
    payload = {
        "id": CLIENT_ID,
        "seq": seq,
        "ts": datetime.now(timezone.utc).isoformat(),
        "voltage": round(base_voltage, 2),
        "current": round(base_current, 3),
        "temperature": round(temp, 2)
    }
    # inject anomalies
    if random.random() < ANOMALY_RATE:
        typ = random.choice(["spike", "stuck", "noise"])
        if typ == "spike":
            payload["voltage"] = round(base_voltage * random.uniform(1.5, 3.0),2)
        elif typ == "stuck":
            payload["voltage"] = payload["voltage"]  # same value repeatedly will be simulated on next iterations
            payload["stuck"] = True
        else:
            payload["voltage"] = payload["voltage"] + random.uniform(-50,50)
            payload["noise"] = True
    # add hash for integrity check
    h = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    payload["sha256"] = h
    return payload

def on_connect(client, userdata, flags, rc):
    print("Connected with rc:", rc)

def main():
    client = mqtt.Client(client_id=CLIENT_ID)
    client.on_connect = on_connect
    try:
        client.tls_set(ca_certs=CA, certfile=CLIENT_CERT, keyfile=CLIENT_KEY, cert_reqs=ssl.CERT_REQUIRED)
    except Exception as e:
        print("TLS setup error:", e)
    client.connect(BROKER, PORT, keepalive=60)
    client.loop_start()
    seq = 0
    while True:
        seq += 1
        payload = create_payload(seq)
        msg = json.dumps(payload)
        result = client.publish(TOPIC, payload=msg, qos=1)
        print(f"Published seq={seq} qos=1 size={len(msg)}")
        time.sleep(1)

if __name__ == '__main__':
    main()
