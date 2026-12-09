
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CSV_FILE = BASE_DIR / "weather_data.csv"

if not CSV_FILE.exists():
    print("[ERROR] Weather data file not found.")
    raise SystemExit(1)

df = pd.read_csv(CSV_FILE)

if df.empty:
    print("[ERROR] No weather readings available.")
    raise SystemExit(1)

# Analyze simulated readings separately
df = df[df["mode"] == "simulation"]

if df.empty:
    print("[ERROR] No simulated readings available.")
    raise SystemExit(1)

recent = df.tail(20)
latest = recent.iloc[-1]

print("=" * 60)
print("SMART IoT WEATHER STATION")
print("WEATHER DATA ANALYTICS ENGINE")
print("=" * 60)

print(f"Total Records : {len(df)}")
print(f"Analyzed      : {len(recent)}")
print(f"Last Updated  : {latest['timestamp']}")
print(f"Station       : {latest['station']}")
print(f"Mode          : {latest['mode'].upper()}")

metrics = {
    "temperature": ("Temperature", "C"),
    "humidity": ("Humidity", "%"),
    "light": ("Light Level", "%"),
    "rssi": ("WiFi Signal", "dBm")
}

for column, (name, unit) in metrics.items():
    print("\n" + "-" * 40)
    print(name.upper())
    print("-" * 40)

    print(f"Current : {latest[column]:.2f} {unit}")
    print(f"Minimum : {recent[column].min():.2f} {unit}")
    print(f"Maximum : {recent[column].max():.2f} {unit}")
    print(f"Average : {recent[column].mean():.2f} {unit}")

print("\n" + "=" * 60)
print("RECENT WEATHER READINGS")
print("=" * 60)

print(recent[
    [
        "reading_id",
        "temperature",
        "humidity",
        "light",
        "rssi"
    ]
].to_string(index=False))

print("\n[OK] Statistical Analysis Completed")
