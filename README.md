# IoT-Enabled Smart Agriculture Monitoring System

An end-to-end, industry-oriented IoT precision farming system that monitors soil moisture, temperature, humidity, light intensity, and water reservoir levels in real time. The platform implements automated threshold-based relay controls (for irrigation pumps) and provides a premium, interactive glassmorphic web dashboard for sandbox environmental simulation and telemetry analysis.

---

## 1. Project Explanation & Problem Statement

### The Problem
Traditional farming heavily relies on manual monitoring and schedule-based irrigation. This leads to:
* **Over-irrigation/Water Waste**: Agriculture consumes nearly 70% of global freshwater withdrawals.
* **Under-irrigation/Drought Stress**: Crops dry out, causing cell damage and lower yields.
* **Pump Damage**: Irrigation pumps running dry when water tanks are empty.
* **Labor Intensity**: Farmers manually checking remote fields.

### The Solution
This IoT system automates soil watering by maintaining optimal soil hydration while observing water supply availability. It continuously measures ambient humidity/temperature and sunlight, publishing data to a real-time web console.

### Key IoT Concepts Demonstrated
* **Telemetry Data Acquisition**: Multi-sensor integration (ADC and digital protocols).
* **Edge Intelligence**: Microcontroller threshold logic triggers local actuators (relays) without cloud latency.
* **MQTT Telemetry Pipeline**: JSON-structured publish/subscribe telemetry transmission.
* **Actuator Remote Control**: Manual dashboard overrides bypassing automated edge code.
* **Persistent Analytics**: Continuous CSV data logging for historical trend reporting.

---

## 2. Tech Stack Options

For university students, we categorise the implementation stack into three learning phases:

| Component | Option A: Easy (Python Simulation) | Option B: Intermediate (Hybrid) | Option C: Advanced (Hardware + Cloud) |
| :--- | :--- | :--- | :--- |
| **Microcontroller** | Simulated Python Thread | Wokwi Web ESP32 Simulator | Physical ESP32 Node |
| **Sensors** | Virtual Python Mock Values | Simulated DHT22 & Analog Potentiometers | DHT22, Capacitive Soil, LDR, Level Probes |
| **Actuators** | Virtual Pump GUI Indicators | Simulated 5V relay | Optocoupled 5V Relay + DC Pump |
| **Connectivity** | Local IPC (Flask Global States) | MQTT (broker.hivemq.com) | Private MQTT Broker / AWS IoT Core |
| **Dashboard** | Local Flask UI (HTML/CSS/JS) | ThingSpeak / Blynk Mobile App | Grafana + InfluxDB Time-Series DB |

> [!TIP]
> **Recommended Student Setup**: We recommend **Option A/B**. The project is pre-configured with a Flask-based local dashboard and mock sensor thread. This ensures you can run, demonstrate, and commit the entire project without buying hardware or facing connection delays.

---

## 3. Project Architecture

### Data Flow Diagram

```text
  [ FIELD SENSORS ]  -- (ADC / Digital) --> [ MICROCONTROLLER / SIMULATOR ] 
         |                                                 |
         | (Moisture, Temp, LDR, Water)                    | (Local Automations)
         v                                                 v
  [ Telemetry JSON ]                                [ Relay Pin Switch ]
         |                                                 |
         v (Wi-Fi / MQTT or Local Flask API)               v
  [ Dashboard & Charts ] <----+                     [ Water Pump ON / OFF ]
         |                    |
         +-(Refill / override)-+
```

### Core Automation Rules
1. **Irrigation Trigger**: If `Soil Moisture` > `2200 ADC` (Dry) AND `Water Reservoir` > `800 ADC` (Safe) -> Turn Pump **ON**.
2. **Irrigation Deactivation**: If `Soil Moisture` < `1000 ADC` (Wet) OR `Water Reservoir` < `800 ADC` (Critical Empty) -> Turn Pump **OFF**.
3. **Manual Override**: The user can override automation from the dashboard, but safety checks (stopping the pump if the reservoir is dry) are kept active.

---

## 4. Folder Structure

```text
IoT-Smart-Agriculture-Monitoring-System/
│
├── arduino_code/
│   └── esp32_smart_agriculture.ino     # Production ESP32 firmware sketch (C++)
│
├── python_simulation/
│   └── simulator.py                    # Background mock sensor & CSV logging thread
│
├── static/
│   └── style.css                       # Premium glassmorphism stylesheet
│
├── templates/
│   └── index.html                      # Interactive UI dashboard (JS polling + Chart.js)
│
├── data/
│   └── sensor_log.csv                  # Auto-generated CSV telemetry reports
│
├── circuit_diagram/
│   └── esp32_wiring.md                 # Text schematics and safety connections
│
├── docs/
│   └── setup_guide.md                  # System setup and compilation guide
│
├── requirements.txt                    # Python library requirements
├── .gitignore                          # Standard git excludes
└── main.py                             # Main Web Dashboard & simulation server
```

---

## 5. How to Run

For step-by-step setup guides, refer to [setup_guide.md](file:///C:/Users/Admin/.gemini/antigravity/scratch/IoT-Smart-Agriculture-Monitoring-System/docs/setup_guide.md).

### Quick Start (Python Web Dashboard)

1. Open your terminal in this directory:
   ```bash
   cd C:\Users\Admin\.gemini\antigravity\scratch\IoT-Smart-Agriculture-Monitoring-System
   ```
2. Create and activate a Python virtual environment:
   ```bash
   python -m venv venv
   # Windows PowerShell:
   .\venv\Scripts\Activate.ps1
   # macOS/Linux:
   source venv/bin/activate
   ```
3. Install requirements:
   ```bash
   pip install -r requirements.txt
   ```
4. Start the dashboard application:
   ```bash
   python main.py
   ```
5. Open your browser to **`http://127.0.0.1:5000`**.

---

## 6. Virtual Simulation Guide

The Flask web dashboard simulates agricultural sandbox events to showcase system responses:

* **Trigger Heatwave / Drought**: Simulated temperature rises above 38°C, humidity drops, and the soil dries out faster. The dashboard will trigger a **Drought warning** and activate the water pump.
* **Trigger Heavy Storm**: Soil moisture decreases rapidly (gets wetter) and the water reservoir fills up naturally.
* **Manual Override**: Disable **System Automation Mode** on the dashboard and click the **Irrigation Water Pump** switch to manually control watering.
* **Refill Water Reservoir**: Click **Refill Water Reservoir** to reset the water level ADC when the reservoir runs dry.

---

## 7. Day-Wise Proof Building Roadmap (GitHub Strategy)

Use this step-by-step commitment plan to build a credible GitHub history:

* **Day 1: Repository Setup**
  * Create project layout, `.gitignore`, and `requirements.txt`.
  * **Commit message**: `feat: init project folder layout and configuration dependencies`
* **Day 2: ESP32 Firmware Development**
  * Add [esp32_smart_agriculture.ino](file:///C:/Users/Admin/.gemini/antigravity/scratch/IoT-Smart-Agriculture-Monitoring-System/arduino_code/esp32_smart_agriculture.ino) to compile on Arduino IDE.
  * **Commit message**: `feat(hardware): implement ESP32 Arduino telemetry and MQTT connection loop`
* **Day 3: Simulation Core Engine**
  * Add [simulator.py](file:///C:/Users/Admin/.gemini/antigravity/scratch/IoT-Smart-Agriculture-Monitoring-System/python_simulation/simulator.py) to simulate environmental factors.
  * **Commit message**: `feat(sim): build background simulation thread with CSV logging`
* **Day 4: Flask Routing & App Shell**
  * Add [main.py](file:///C:/Users/Admin/.gemini/antigravity/scratch/IoT-Smart-Agriculture-Monitoring-System/main.py) to map API endpoints.
  * **Commit message**: `feat(server): define Flask API routes and background thread triggers`
* **Day 5: Glassmorphism Dashboard**
  * Add [index.html](file:///C:/Users/Admin/.gemini/antigravity/scratch/IoT-Smart-Agriculture-Monitoring-System/templates/index.html) and [style.css](file:///C:/Users/Admin/.gemini/antigravity/scratch/IoT-Smart-Agriculture-Monitoring-System/static/style.css).
  * **Commit message**: `feat(ui): style premium glassmorphic dashboard with live updates`
* **Day 6: Documentation & Validation**
  * Complete README, wiring specifications, and verify CSV exports.
  * **Commit message**: `docs: write master README, wiring schemas, and setup instructions`

---

## 8. Portfolio Screenshots Checklist

To make your repository highly professional, capture and upload the following screenshots:
1. **Folder Layout**: Capture a screenshot of the project file list.
2. **Dashboard Overview**: Capture the glassmorphic dashboard in "Normal Day" simulation.
3. **Drought Alert**: Trigger a "Heatwave" and capture the warning label.
4. **Relay Automation**: Capture the terminal showing `Pump turned ON | Reason: Soil dry`.
5. **CSV Log File**: Open `data/sensor_log.csv` in Excel or VS Code and capture the populated table.

---

## 9. Interview Preparation Q&A

### 1. Explain your project.
* **HR-Friendly Answer**: I developed an IoT-Enabled Smart Agriculture Monitoring System. It uses sensors to track soil wetness, temperature, humidity, sunlight, and water tank levels. When the soil becomes dry, it automatically turns on an irrigation pump, making sure not to run the pump if the water reservoir is empty. It also features a real-time web dashboard for remote control and simulation, helping farmers save up to 30% of water.
* **Technical Answer**: The project consists of two core components: an ESP32 firmware sketch and a local Python Flask web simulator. The ESP32 code reads analog sensors, performs local threshold comparisons for low-latency relay switching, and publishes JSON telemetry payloads over MQTT. The Python component simulates environmental diurnal curves (sinusoidal temperature/light trends) and soil drying patterns. It offers a premium Glassmorphic web frontend, real-time Chart.js tracking, interactive API commands, and CSV data-logging.

### 2. What problem does this project solve?
* **Answer**: It addresses manual monitoring and water waste in farming. By matching watering cycles with real-time soil moisture and monitoring water storage levels, it ensures crops are watered only when necessary. This protects pumps from running dry and reduces labor costs.

### 3. Which sensors are used, and how do they function?
* **Answer**: We use a **DHT22** for temperature and humidity (transmitting digital signals), a **Capacitive Soil Moisture Sensor** (measuring soil dielectric permittivity and outputting analog voltage), a **Photoresistor (LDR)** in a voltage divider setup to measure light, and a resistive or ultrasonic **Water Level Sensor** to track water reserves.

### 4. Why did you choose an ESP32 over an Arduino Uno?
* **Answer**: The ESP32 features built-in Wi-Fi and Bluetooth controllers, a faster dual-core 240MHz processor, and a higher 12-bit ADC resolution (0-4095) compared to the Arduino Uno's 10-bit resolution (0-1023) and lack of native wireless connectivity. This makes the ESP32 ideal for IoT applications.

### 5. How does the automated irrigation logic work?
* **Answer**: The microcontroller compares the soil moisture ADC value with a threshold (e.g., 2200). If the moisture is above this value (indicating dry soil) AND the water level sensor is above its low threshold (indicating water is available), it triggers the relay pin. When the moisture falls below 1000, it shuts off the pump.

### 6. What is the role of the 5V relay module?
* **Answer**: An ESP32's GPIO pins operate at 3.3V with a maximum current of 40mA, which cannot directly power a water pump motor. A relay module acts as an electromagnetic switch, allowing the low-power ESP32 signal to control the higher voltage and current needed for the pump.

### 7. How does the Python simulation mimic real-world conditions?
* **Answer**: The Python script uses sinusoidal math matching the system clock time to simulate daily light and temperature trends. It also increases soil moisture levels when the pump state is active and decreases them at varying rates depending on weather conditions (normal, heatwave, or rain).

### 8. What is the benefit of data logging?
* **Answer**: The simulator saves readings to `data/sensor_log.csv` every interval. In a real farm, logging historical data helps analyze crop watering patterns, optimize water usage, and train machine learning models for predictive irrigation.

### 9. What challenges did you face, and how did you resolve them?
* **Answer**: The main challenge was testing without physical hardware. I resolved this by building a Python mock thread that updates environmental values dynamically. I also calibrated the inverse relationship between soil moisture ADC values and actual soil wetness (since higher ADC resistance means drier soil).

### 10. How can this project be scaled or improved for industrial deployment?
* **Answer**:
  1. **Wireless Range**: Use LoRaWAN instead of Wi-Fi for long-distance connectivity across large fields.
  2. **Power Source**: Add a solar panel with a TP4056 charge controller and a Li-ion battery.
  3. **Weather API**: Integrate weather forecasts to delay scheduled watering if rain is predicted.
  4. **Industrial Probes**: Use RS485-based Modbus soil sensors for soil pH, nitrogen, phosphorus, and potassium (NPK) readings.
