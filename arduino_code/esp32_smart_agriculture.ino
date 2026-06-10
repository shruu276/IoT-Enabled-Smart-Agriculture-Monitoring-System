/**
 * @file esp32_smart_agriculture.ino
 * @brief IoT-Enabled Smart Agriculture Monitoring System Firmware for ESP32
 * @details Reads temperature, humidity, light intensity, soil moisture, and water level,
 *          publishes JSON payloads to an MQTT broker, controls a water pump relay,
 *          and handles manual command overrides.
 * 
 * Hardware Wiring:
 * - DHT22: Data -> GPIO 4 (10k Pull-up), VCC -> 3.3V, GND -> GND
 * - Capacitive Soil Moisture: A0 -> GPIO 34 (ADC), VCC -> 3.3V, GND -> GND
 * - LDR: Analog Out -> GPIO 35 (ADC with 10k resistor to GND), VCC -> 3.3V
 * - Water Level Sensor: Analog Out -> GPIO 32, VCC -> 3.3V, GND -> GND
 * - Relay (Water Pump): IN -> GPIO 25, VCC -> 5V, GND -> GND
 */

#include <WiFi.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>
#include "DHT.h"

// --- Pin Definitions ---
#define DHTPIN 4
#define DHTTYPE DHT22
#define SOIL_PIN 34
#define LDR_PIN 35
#define WATER_LEVEL_PIN 32
#define RELAY_PIN 25
#define GROW_LIGHT_PIN 26

// --- Sensor Thresholds ---
const int SOIL_DRY_THRESHOLD = 1500;   // Value below this means dry (Analog ADC ranges 0-4095)
const int WATER_LOW_THRESHOLD = 800;   // Critical water level in the storage tank
const float TEMP_HIGH_THRESHOLD = 35.0; // Dynamic fan/cooling triggering temp

// --- Wi-Fi & MQTT Configuration ---
const char* ssid = "Your_SSID";             // Replace with local Wi-Fi SSID
const char* password = "Your_PASSWORD";     // Replace with local Wi-Fi Password
const char* mqtt_server = "broker.hivemq.com"; // Public testing broker
const int mqtt_port = 1883;

// MQTT Topics
const char* topic_telemetry = "farm/node1/data";
const char* topic_status = "farm/node1/status";
const char* topic_control = "farm/node1/control"; // Subscribe to manual pump control

// --- Instances ---
DHT dht(DHTPIN, DHTTYPE);
WiFiClient espClient;
PubSubClient client(espClient);

// --- State Variables ---
bool pumpState = false;
bool growLightState = false;
bool manualOverride = false;
unsigned long lastPublishTime = 0;
const unsigned long publishInterval = 5000; // Publish every 5 seconds

// Initialize WiFi
void setup_wifi() {
  delay(10);
  Serial.println();
  Serial.print("Connecting to Wi-Fi: ");
  Serial.println(ssid);

  WiFi.begin(ssid, password);

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("");
  Serial.println("Wi-Fi Connected successfully!");
  Serial.print("IP Address: ");
  Serial.println(WiFi.localIP());
}

// MQTT Callback to handle manual pump control commands
void callback(char* topic, byte* payload, unsigned int length) {
  Serial.print("Message arrived on topic [");
  Serial.print(topic);
  Serial.print("]: ");
  
  String message = "";
  for (int i = 0; i < length; i++) {
    message += (char)payload[i];
  }
  Serial.println(message);

  // Parse JSON message or direct string command
  StaticJsonDocument<200> doc;
  DeserializationError error = deserializeJson(doc, message);

  if (error) {
    // Fallback if not JSON
    if (message == "PUMP_ON") {
      manualOverride = true;
      setPump(true, "Manual ON command received");
    } else if (message == "PUMP_OFF") {
      manualOverride = true;
      setPump(false, "Manual OFF command received");
    } else if (message == "AUTO") {
      manualOverride = false;
      Serial.println("Switched back to Automatic control mode.");
    }
  } else {
    // Process JSON command
    if (doc.containsKey("pump")) {
      String command = doc["pump"].as<String>();
      if (command == "ON") {
        manualOverride = true;
        setPump(true, "MQTT Command: ON");
      } else if (command == "OFF") {
        manualOverride = true;
        setPump(false, "MQTT Command: OFF");
      } else if (command == "AUTO") {
        manualOverride = false;
        Serial.println("MQTT Command: Auto Control Mode");
      }
    }
    if (doc.containsKey("light_led")) {
      String command = doc["light_led"].as<String>();
      if (command == "ON") {
        manualOverride = true;
        setGrowLight(true, "MQTT Command: Light ON");
      } else if (command == "OFF") {
        manualOverride = true;
        setGrowLight(false, "MQTT Command: Light OFF");
      }
    }
  }
}

// Reconnect to MQTT Broker
void reconnect() {
  while (!client.connected()) {
    Serial.print("Attempting MQTT connection...");
    // Create a unique client ID based on ESP32 MAC address
    String clientId = "ESP32FarmNode-" + String(random(0xffff), HEX);
    
    if (client.connect(clientId.c_str())) {
      Serial.println("connected to broker!");
      // Subscribe to control commands
      client.subscribe(topic_control);
      // Publish initial offline status recovery
      client.publish(topic_status, "ESP32 Active");
    } else {
      Serial.print("failed, rc=");
      Serial.print(client.state());
      Serial.println(" try again in 5 seconds");
      delay(5000);
    }
  }
}

// Turn pump relay ON/OFF and publish status
void setPump(bool state, const char* reason) {
  pumpState = state;
  // Relays are often active-LOW or active-HIGH. 
  // Here, LOW turns the relay ON (common for optocoupled relays)
  digitalWrite(RELAY_PIN, state ? LOW : HIGH); 
  
  Serial.print("Pump Status Change: ");
  Serial.print(state ? "ON" : "OFF");
  Serial.print(" | Reason: ");
  Serial.println(reason);

  // Publish state change to MQTT
  String statusMsg = state ? "PumpON" : "PumpOFF";
  client.publish(topic_status, statusMsg.c_str());
}

// Turn Grow Light ON/OFF and publish status
void setGrowLight(bool state, const char* reason) {
  growLightState = state;
  // LEDs are active-HIGH in this circuit
  digitalWrite(GROW_LIGHT_PIN, state ? HIGH : LOW);
  
  Serial.print("Grow Light Status Change: ");
  Serial.print(state ? "ON" : "OFF");
  Serial.print(" | Reason: ");
  Serial.println(reason);

  String statusMsg = state ? "LightON" : "LightOFF";
  client.publish(topic_status, statusMsg.c_str());
}

void setup() {
  Serial.begin(115200);
  
  // Set Pin Modes
  pinMode(RELAY_PIN, OUTPUT);
  // Default to OFF (HIGH for active-LOW relay)
  digitalWrite(RELAY_PIN, HIGH); 
  
  pinMode(SOIL_PIN, INPUT);
  pinMode(LDR_PIN, INPUT);
  pinMode(WATER_LEVEL_PIN, INPUT);
  
  pinMode(GROW_LIGHT_PIN, OUTPUT);
  digitalWrite(GROW_LIGHT_PIN, LOW); // Default OFF

  // Initialize sensors
  dht.begin();
  
  setup_wifi();
  client.setServer(mqtt_server, mqtt_port);
  client.setCallback(callback);
}

void loop() {
  if (!client.connected()) {
    reconnect();
  }
  client.loop();

  unsigned long now = millis();
  if (now - lastPublishTime > publishInterval) {
    lastPublishTime = now;

    // Read Sensors
    float temp = dht.readTemperature();
    float hum = dht.readHumidity();
    int soilRaw = analogRead(SOIL_PIN);
    int lightRaw = analogRead(LDR_PIN);
    int waterRaw = analogRead(WATER_LEVEL_PIN);

    // Check if DHT sensor read failed
    if (isnan(temp) || isnan(hum)) {
      Serial.println("Failed to read from DHT sensor! Logging fallback defaults.");
      temp = 25.0; // Fallback
      hum = 50.0;
    }

    // --- Automatic Irrigation Decision Logic ---
    if (!manualOverride) {
      if (waterRaw < WATER_LOW_THRESHOLD) {
        // Stop pump to prevent dry running if source water tank is empty
        if (pumpState) {
          setPump(false, "Auto-off: Low Water Level in supply tank");
        }
      } else if (soilRaw > SOIL_DRY_THRESHOLD) {
        // Soil is dry (analog reading is high because moisture lowers resistance)
        if (!pumpState) {
          setPump(true, "Auto-on: Soil Moisture below threshold");
        }
      } else {
        // Soil is sufficiently wet
        if (pumpState) {
          setPump(false, "Auto-off: Sufficient Soil Moisture reached");
        }
      }
      
      // --- Automatic Grow Light Decision Logic ---
      if (lightRaw < 1000) { // Wokwi photoresistor dark threshold
        if (!growLightState) {
          setGrowLight(true, "Auto-on: Ambient light below threshold");
        }
      } else {
        if (growLightState) {
          setGrowLight(false, "Auto-off: Ambient light sufficient");
        }
      }
    }

    // --- Format Data as JSON payload ---
    StaticJsonDocument<256> jsonDoc;
    jsonDoc["temp"] = round(temp * 10) / 10.0;
    jsonDoc["hum"] = round(hum * 10) / 10.0;
    jsonDoc["soil"] = soilRaw;
    jsonDoc["light"] = lightRaw;
    jsonDoc["water"] = waterRaw;
    jsonDoc["pump"] = pumpState ? "ON" : "OFF";
    jsonDoc["light_led"] = growLightState ? "ON" : "OFF";
    jsonDoc["mode"] = manualOverride ? "MANUAL" : "AUTO";

    char jsonBuffer[256];
    serializeJson(jsonDoc, jsonBuffer);

    // Print values to local Serial Monitor
    Serial.print("Telemetry sent: ");
    Serial.println(jsonBuffer);

    // Publish to Broker
    client.publish(topic_telemetry, jsonBuffer);
  }
}
