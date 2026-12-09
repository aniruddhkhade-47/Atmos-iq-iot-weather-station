
import requests
import csv
import time
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
ALERT_FILE = BASE_DIR / "alert_history.csv"

API_URL = "http://127.0.0.1:5000/api/weather"
CHECK_INTERVAL = 5

previous_alerts = set()
previous_status = None
api_available = None

FIELDS = [
    "timestamp",
    "station",
    "severity",
    "event",
    "message",
    "temperature",
    "humidity",
    "light",
    "rssi",
    "mode"
]


def initialize_file():
    if not ALERT_FILE.exists() or ALERT_FILE.stat().st_size == 0:
        with open(
            ALERT_FILE, "w",
            newline="", encoding="utf-8"
        ) as file:
            writer = csv.writer(file)
            writer.writerow(FIELDS)


def log_alert(severity, event, message, latest=None):
    latest = latest or {}

    timestamp = datetime.now().astimezone().isoformat(
        timespec="seconds"
    )

    record = [
        timestamp,
        latest.get("station", "station01"),
        severity,
        event,
        message,
        latest.get("temperature", ""),
        latest.get("humidity", ""),
        latest.get("light", ""),
        latest.get("rssi", ""),
        latest.get("mode", "unknown")
    ]

    with open(
        ALERT_FILE, "a",
        newline="", encoding="utf-8"
    ) as file:
        writer = csv.writer(file)
        writer.writerow(record)

    print(
        f"[{timestamp}] "
        f"[{severity}] {message}",
        flush=True
    )


def monitor_weather():
    global previous_alerts
    global previous_status
    global api_available

    response = requests.get(API_URL, timeout=5)
    response.raise_for_status()

    data = response.json()

    if data.get("status") != "success":
        raise ValueError("Weather API unavailable")

    latest = data["latest"]
    current_status = data["device_status"]

    if api_available is False:
        log_alert(
            "RECOVERY",
            "API_RESTORED",
            "Weather API connection restored"
        )

    api_available = True

    # Detect stale data
    if current_status == "offline":
        if previous_status != "offline":
            log_alert(
                "CRITICAL",
                "DATA_OFFLINE",
                "Weather station data is not updating",
                latest
            )

    # Detect recovery
    elif current_status == "online":
        if previous_status == "offline":
            log_alert(
                "RECOVERY",
                "DATA_RESTORED",
                "Weather station data restored",
                latest
            )

    previous_status = current_status

    # Process environmental threshold alerts
    current_alerts = set()

    if current_status == "online":

        for alert in data.get("alerts", []):

            if alert.get("type") == "danger":
                continue

            message = alert["message"]
            current_alerts.add(message)

            if message not in previous_alerts:
                log_alert(
                    "WARNING",
                    "THRESHOLD_EXCEEDED",
                    message,
                    latest
                )

        # Detect cleared warnings
        for message in previous_alerts - current_alerts:
            log_alert(
                "RECOVERY",
                "THRESHOLD_NORMAL",
                "Warning cleared: " + message,
                latest
            )

        previous_alerts = current_alerts


initialize_file()

print("=" * 55)
print("ATMOS IQ - INTELLIGENT ALERT MONITOR")
print("=" * 55)
print("Monitoring interval: 5 seconds")
print("Alert storage:", ALERT_FILE)
print("Alert monitoring started...")
print("Press CTRL+C to stop.")
print("=" * 55)

try:
    while True:

        try:
            monitor_weather()

        except (requests.RequestException, ValueError, KeyError):

            if api_available is not False:
                log_alert(
                    "CRITICAL",
                    "API_UNAVAILABLE",
                    "Unable to retrieve weather API data"
                )

            api_available = False

        time.sleep(CHECK_INTERVAL)

except KeyboardInterrupt:
    print("\nAlert monitoring stopped.")

