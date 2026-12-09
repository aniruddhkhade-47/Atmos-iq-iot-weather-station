
import json
import csv
import math
from datetime import datetime
from pathlib import Path
from getpass import getpass

import paho.mqtt.client as mqtt

# MQTT configuration
BROKER = "127.0.0.1"
PORT = 1883
USERNAME = "weatherstation"
PASSWORD = getpass("Enter MQTT password: ")
TOPIC = "weather/station01/data"

# Storage configuration
BASE_DIR = Path(__file__).resolve().parent
CSV_FILE = BASE_DIR / "weather_data.csv"

FIELDS = [
    "timestamp",
    "device",
    "station",
    "mode",
    "reading_id",
    "temperature",
    "humidity",
    "light",
    "rssi"
]

received_count = 0

# Create CSV file with headers
if not CSV_FILE.exists() or CSV_FILE.stat().st_size == 0:
    with CSV_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()


# MQTT connection handler
def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("\n[OK] MQTT Broker Connected")
        client.subscribe(TOPIC)
        print(f"[OK] Subscribed to: {TOPIC}")
        print("[INFO] Waiting for weather data...\n")
    else:
        print(f"[ERROR] Connection failed: {reason_code}")


# Incoming MQTT message handler
def on_message(client, userdata, message):
    global received_count

    try:
        data = json.loads(message.payload.decode("utf-8"))

        # Validate required fields
        for field in FIELDS[1:]:
            if field not in data:
                raise ValueError(f"Missing field: {field}")

        # Validate numeric readings
        for field in ["temperature", "humidity", "light", "rssi"]:
            value = float(data[field])
            if not math.isfinite(value):
                raise ValueError(f"Invalid value: {field}")
            data[field] = value

        if not 0 <= data["humidity"] <= 100:
            raise ValueError("Invalid humidity")

        if not 0 <= data["light"] <= 100:
            raise ValueError("Invalid light level")

        timestamp = datetime.now().astimezone().isoformat(
            timespec="seconds"
        )

        record = {"timestamp": timestamp}

        for field in FIELDS[1:]:
            record[field] = data[field]

        # Save reading permanently
        with CSV_FILE.open("a", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            writer.writerow(record)

        received_count += 1

        print("=" * 50)
        print("WEATHER DATA RECEIVED")
        print("=" * 50)
        print(f"Timestamp   : {timestamp}")
        print(f"Device      : {data['device']}")
        print(f"Station     : {data['station']}")
        print(f"Mode        : {data['mode'].upper()}")
        print(f"Reading ID  : {data['reading_id']}")
        print(f"Temperature : {data['temperature']} C")
        print(f"Humidity    : {data['humidity']} %")
        print(f"Light Level : {data['light']} %")
        print(f"WiFi Signal : {data['rssi']} dBm")
        print(f"Total Saved : {received_count}")
        print("[OK] CSV Record Saved")
        print("=" * 50)

    except Exception as error:
        print(f"[ERROR] {error}")


# Initialize MQTT client
client = mqtt.Client(
    mqtt.CallbackAPIVersion.VERSION2,
    client_id="WeatherStationBackend"
)

client.username_pw_set(USERNAME, PASSWORD)
client.on_connect = on_connect
client.on_message = on_message
client.reconnect_delay_set(min_delay=1, max_delay=30)

print("=" * 50)
print("SMART IoT WEATHER STATION")
print("PYTHON DATA COLLECTION BACKEND")
print("=" * 50)
print(f"Broker: {BROKER}:{PORT}")
print(f"Storage: {CSV_FILE}")

try:
    client.connect(BROKER, PORT, 60)
    client.loop_forever()

except KeyboardInterrupt:
    print("\n[INFO] Backend stopped.")
    client.disconnect()

except OSError as error:
    print(f"[ERROR] MQTT connection failed: {error}")
