
from flask import Flask, render_template, jsonify, send_file
import pandas as pd
from pathlib import Path
from datetime import datetime

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
CSV_FILE = BASE_DIR / "weather_data.csv"

# Configuration
OFFLINE_TIMEOUT = 20

THRESHOLDS = {
    "temperature_high": 32,
    "humidity_high": 80,
    "humidity_low": 30,
    "light_low": 20,
    "rssi_low": -75
}


# Dashboard homepage
@app.route("/")
def dashboard():
    return render_template("index.html")


# Weather data API
@app.route("/api/weather")
def weather_api():

    if not CSV_FILE.exists():
        return jsonify({
            "status": "no_data",
            "message": "Weather data file not found"
        }), 404

    try:
        df = pd.read_csv(CSV_FILE)

        if df.empty:
            return jsonify({
                "status": "no_data",
                "message": "No weather readings available"
            }), 404

        # Keep simulation data separate
        df = df[df["mode"] == "simulation"]

        if df.empty:
            return jsonify({
                "status": "no_data",
                "message": "No simulation readings available"
            }), 404

        recent = df.tail(20)
        latest = recent.iloc[-1]

        # Device status detection
        last_seen = datetime.fromisoformat(
            str(latest["timestamp"])
        )

        now = datetime.now().astimezone()

        seconds_since_update = max(
            0, (now - last_seen).total_seconds()
        )

        device_status = (
            "online"
            if seconds_since_update <= OFFLINE_TIMEOUT
            else "offline"
        )

        # Statistical analysis
        statistics = {}

        for column in [
            "temperature",
            "humidity",
            "light",
            "rssi"
        ]:
            statistics[column] = {
                "minimum": round(
                    float(recent[column].min()), 2
                ),
                "maximum": round(
                    float(recent[column].max()), 2
                ),
                "average": round(
                    float(recent[column].mean()), 2
                )
            }

        # Threshold alerts
        alerts = []

        if latest["temperature"] > THRESHOLDS["temperature_high"]:
            alerts.append({
                "type": "warning",
                "message": "High simulated temperature detected"
            })

        if latest["humidity"] > THRESHOLDS["humidity_high"]:
            alerts.append({
                "type": "warning",
                "message": "High simulated humidity detected"
            })

        if latest["humidity"] < THRESHOLDS["humidity_low"]:
            alerts.append({
                "type": "warning",
                "message": "Low simulated humidity detected"
            })

        if latest["light"] < THRESHOLDS["light_low"]:
            alerts.append({
                "type": "warning",
                "message": "Low simulated light level detected"
            })

        if latest["rssi"] < THRESHOLDS["rssi_low"]:
            alerts.append({
                "type": "warning",
                "message": "Weak Wi-Fi signal in latest reading"
            })

        if device_status == "offline":
            alerts.append({
                "type": "danger",
                "message": "Weather station data is not updating"
            })

        # API response
        return jsonify({
            "status": "success",
            "device_status": device_status,
            "seconds_since_update": round(
                seconds_since_update, 1
            ),
            "total_records": len(df),
            "analyzed_records": len(recent),
            "latest": latest.to_dict(),
            "statistics": statistics,
            "history": recent.to_dict(orient="records"),
            "alerts": alerts,
            "thresholds": THRESHOLDS
        })

    except Exception as error:
        app.logger.exception("Weather API error")

        return jsonify({
            "status": "error",
            "message": "Unable to process weather data"
        }), 500


# Download weather CSV
@app.route("/api/download")
def download_csv():

    if not CSV_FILE.exists():
        return jsonify({
            "status": "error",
            "message": "CSV file not found"
        }), 404

    return send_file(
        CSV_FILE,
        as_attachment=True,
        download_name="weather_data.csv"
    )


# Start Flask server
if __name__ == "__main__":

    print("=" * 55)
    print("ATMOS IQ - SMART IoT WEATHER STATION")
    print("FLASK DASHBOARD SERVER")
    print("=" * 55)
    print("Dashboard: http://127.0.0.1:5000")
    print("Weather API: http://127.0.0.1:5000/api/weather")
    print("CSV Download: http://127.0.0.1:5000/api/download")
    print("=" * 55)

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
