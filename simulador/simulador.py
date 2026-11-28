import json
import os
import random
import time
from datetime import datetime, timezone
from dotenv import load_dotenv
import paho.mqtt.client as mqtt

load_dotenv()

PATIENTS = ["P432", "P001", "P002", "P003", "P004", "P005", "P006", "P007", "P008", "P009"]
ANOMALOUS_PATIENT = "P432"

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.username_pw_set(os.getenv("MQTT_USER"), os.getenv("MQTT_PASSWORD"))
client.connect("127.0.0.1", 1883, 60)
client.loop_start()

start_time = time.time()

try:
    while True:
        elapsed = time.time() - start_time
        for pid in PATIENTS:
            if pid == ANOMALOUS_PATIENT and 120 <= elapsed < 300:
                bpm = random.randint(125, 145)
                spo2 = random.randint(86, 90)
            else:
                bpm = max(45, round(random.gauss(75, 8)))
                spo2 = max(90, min(100, round(random.gauss(97, 2))))

            payload = {
                "patient_id": pid,
                "ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "bpm": bpm,
                "spo2": spo2,
            }
            client.publish(f"clinsense/pacientes/{pid}/telemetria", json.dumps(payload), qos=1)
        print(f"[t={int(elapsed)}s] 10 leituras enviadas (anomalia P432={'SIM' if 120 <= elapsed < 300 else 'NAO'})")
        time.sleep(5)
except KeyboardInterrupt:
    client.loop_stop()
    client.disconnect()
