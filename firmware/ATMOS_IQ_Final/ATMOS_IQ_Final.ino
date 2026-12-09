
#include <WiFi.h>
#include <PubSubClient.h>
#include <DHT.h>

#define DHTPIN 4
#define DHTTYPE DHT11
#define LDRPIN 5

const char* ssid = "YOUR_WIFI_NAME";
const char* wifi_password = "YOUR_WIFI_PASSWORD";

const char* mqtt_server = "YOUR_BROKER_IP";
const int mqtt_port = 1883;

const char* mqtt_user = "weatherstation";
const char* mqtt_password = "YOUR_MQTT_PASSWORD";

const char* topic = "weather/station01/data";

WiFiClient espClient;
PubSubClient client(espClient);
DHT dht(DHTPIN, DHTTYPE);

unsigned long readingId = 0;
unsigned long lastPublish = 0;

void connectWiFi() {
  WiFi.begin(ssid, wifi_password);

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("\nWiFi Connected");
  Serial.println(WiFi.localIP());
}

void reconnectMQTT() {
  while (!client.connected()) {
    if (client.connect(
      "WeatherStation01",
      mqtt_user,
      mqtt_password
    )) {
      Serial.println("MQTT Connected");
    } else {
      Serial.print("MQTT Error: ");
      Serial.println(client.state());
      delay(3000);
    }
  }
}

void setup() {
  Serial.begin(115200);
  dht.begin();
  pinMode(LDRPIN, INPUT);

  delay(2000);

  Serial.println("ATMOS IQ - PHYSICAL MODE");

  connectWiFi();
  client.setServer(mqtt_server, mqtt_port);
  client.setBufferSize(512);
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) {
    connectWiFi();
  }

  if (!client.connected()) {
    reconnectMQTT();
  }

  client.loop();

  if (millis() - lastPublish >= 5000) {
    lastPublish = millis();

    float temperature = dht.readTemperature();
    float humidity = dht.readHumidity();

    int light = digitalRead(LDRPIN);
    int rssi = WiFi.RSSI();

    if (isnan(temperature) || isnan(humidity)) {
      Serial.println("DHT11 SENSOR ERROR");
      return;
    }

    readingId++;

    char payload[350];

    snprintf(
      payload,
      sizeof(payload),
      "{\"device\":\"ESP32-S3\","
      "\"station\":\"station01\","
      "\"mode\":\"physical\","
      "\"reading_id\":%lu,"
      "\"temperature\":%.2f,"
      "\"humidity\":%.2f,"
      "\"light\":%d,"
      "\"rssi\":%d}",
      readingId,
      temperature,
      humidity,
      light,
      rssi
    );

    if (client.publish(topic, payload)) {
      Serial.println("REAL MQTT DATA PUBLISHED");
      Serial.println(payload);
    } else {
      Serial.println("MQTT PUBLISH FAILED");
    }
  }
}
