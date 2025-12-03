import os
import json
import sqlite3
import hashlib
from datetime import datetime, timezone, timedelta
import ssl
import paho.mqtt.client as mqtt

BROKER = os.getenv('MQTT_BROKER','mosquitto')
PORT = int(os.getenv('MQTT_PORT','8883'))
TOPIC = os.getenv('MQTT_TOPIC','smartenergy/sensor1/data')
CLIENT_ID = os.getenv('CLIENT_ID','processor1')

CA = '/mosquitto/certs/ca.crt'
CLIENT_CERT = '/mosquitto/certs/client.crt'
CLIENT_KEY = '/mosquitto/certs/client.key'

DB_PATH = '/app/data/telemetry.db'
os.makedirs('/app/data', exist_ok=True)

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS telemetry
                 (id TEXT, seq INTEGER, ts TEXT, voltage REAL, current REAL, temperature REAL, sha256 TEXT, received_ts TEXT)''')
    conn.commit()
    return conn

def validate_message(msg):
    try:
        payload = json.loads(msg)
    except:
        return False, "invalid-json"
    required = ["id","seq","ts","voltage","current","temperature","sha256"]
    for r in required:
        if r not in payload:
            return False, f"missing-{r}"
    # check hash
    sha = payload.pop("sha256")
    comp = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    payload["sha256"]=sha
    if comp != sha:
        return False, "hash-mismatch"
    # check timestamp (not too old/future)
    try:
        t = datetime.fromisoformat(payload["ts"])
        now = datetime.now(timezone.utc)
        if abs((now - t).total_seconds()) > 300:
            return False, "ts-outside-window"
    except Exception as e:
        return False, "ts-parse-error"
    return True, payload

def on_connect(client, userdata, flags, rc):
    print("Processor connected rc=", rc)
    client.subscribe(TOPIC, qos=1)

def on_message(client, userdata, message):
    payload_raw = message.payload.decode()
    ok, res = validate_message(payload_raw)
    if not ok:
        print("Validation failed:", res)
        return
    payload = res
    conn = userdata['db']
    c = conn.cursor()
    c.execute("INSERT INTO telemetry VALUES (?,?,?,?,?,?,?,datetime('now'))",
              (payload['id'], payload['seq'], payload['ts'], payload['voltage'], payload['current'], payload['temperature'], payload['sha256']))
    conn.commit()
    print(f"Saved seq={payload['seq']} id={payload['id']}")

def main():
    conn = init_db()
    client = mqtt.Client(client_id=CLIENT_ID)
    client.on_connect = on_connect
    client.on_message = on_message
    client.user_data_set({'db': conn})
    try:
        client.tls_set(ca_certs=CA, certfile=CLIENT_CERT, keyfile=CLIENT_KEY)
    except Exception as e:
        print("TLS setup:", e)
    client.connect(BROKER, PORT, keepalive=60)
    client.loop_forever()

if __name__ == '__main__':
    main()
