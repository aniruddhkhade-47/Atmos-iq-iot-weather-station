# ATMOS IQ
### Intelligent IoT Weather Monitoring System

ATMOS IQ is an IoT-based environmental monitoring platform
using ESP32-S3, MQTT, Python and Flask.

## Features

- Temperature and humidity monitoring
- Digital light detection
- Real-time MQTT communication
- Interactive web dashboard
- Historical data visualization
- Statistical analysis
- Environmental alerts
- Audio notifications
- CSV data export
- Device connectivity monitoring

## System Architecture

```mermaid
flowchart TD
    A[DHT11 Sensor] --> C[ESP32-S3]
    B[LDR Sensor] --> C
    C --> D[MQTT Broker]
    D --> E[Python Backend]
    E --> F[CSV Storage]
    F --> G[Flask API]
    G --> H[Web Dashboard]
    G --> I[Alert Monitor]
```

## Technology Stack

| Component | Technology |
|---|---|
| Microcontroller | ESP32-S3 |
| Sensors | DHT11 and LDR |
| Communication | MQTT |
| Broker | Eclipse Mosquitto |
| Backend | Python |
| Web Framework | Flask |
| Frontend | HTML, CSS, JavaScript |
| Analytics | Pandas |
| Storage | CSV |

## Hardware Connections

| Sensor | Pin | ESP32-S3 |
|---|---|---|
| DHT11 | VCC | 3V3 |
| DHT11 | DATA | GPIO 4 |
| DHT11 | GND | GND |
| LDR | VCC | 3V3 |
| LDR | DO | GPIO 5 |
| LDR | GND | GND |

## Installation

Clone the repository:

    git clone https://github.com/aniruddhkhade-47/Atmos-iq-iot-weather-station.git
    cd atmos-iq-iot-weather-station

Create a virtual environment:

    python -m venv venv

Install dependencies:

    .\venv\Scripts\python.exe -m pip install -r requirements.txt

Install Mosquitto and configure MQTT authentication.
Use mosquitto.example.conf as a starting point.

For physical ESP32 connectivity, configure a trusted LAN
listener and set the broker IP in the Arduino firmware.

Run each service in a separate terminal:

    .\venv\Scripts\python.exe backend.py
    .\venv\Scripts\python.exe app.py
    .\venv\Scripts\python.exe alert_monitor.py

Open the dashboard:

http://127.0.0.1:5000

## Security

- Authenticated MQTT communication
- Private credentials excluded from GitHub
- Input validation
- Local data storage

MQTT traffic is not encrypted in the current configuration.
Use only on a trusted network.

## Current Project Status

- Physical sensor testing completed
- MQTT firmware implemented
- Python backend implemented
- Dashboard tested in simulation mode
- Physical dashboard integration pending
- Public deployment pending

## Limitations

- Digital LDR output is binary, not a lux measurement.
- Atmospheric pressure sensor is not installed.

## Developer

aniruddhkhade-47

ATMOS IQ | Intelligent Environmental Monitoring
