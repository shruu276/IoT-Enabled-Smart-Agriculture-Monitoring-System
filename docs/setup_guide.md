# Setup and Installation Guide

This guide explains how to set up both the **ESP32 physical microcontroller** environment and the **Python-based interactive web simulation**.

---

## 1. Local Python Simulation Dashboard Setup

If you do not have physical hardware or want to run the project locally on your laptop, follow these steps to deploy the web simulator and dashboard:

### Prerequisites
* **Python 3.8 or higher** installed on your system.
* A web browser.

### Installation Steps

1. **Open your command terminal** (PowerShell/Command Prompt on Windows, or Terminal on macOS/Linux).
2. **Navigate** into the project folder:
   ```bash
   cd C:\Users\Admin\.gemini\antigravity\scratch\IoT-Smart-Agriculture-Monitoring-System
   ```
3. **Create a Python Virtual Environment**:
   ```bash
   python -m venv venv
   ```
4. **Activate the Virtual Environment**:
   * **Windows (PowerShell)**:
     ```powershell
     .\venv\Scripts\Activate.ps1
     ```
   * **Windows (Command Prompt)**:
     ```cmd
     .\venv\Scripts\activate.bat
     ```
   * **macOS / Linux**:
     ```bash
     source venv/bin/activate
     ```
5. **Install Python Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
6. **Start the Simulator & Flask Application**:
   ```bash
   python main.py
   ```
7. **Access the Dashboard**:
   Open your browser and navigate to: **`http://127.0.0.1:5000`**

---

## 2. Arduino IDE & ESP32 Board Setup

To compile and upload the firmware code to a physical ESP32 node, follow these setup steps:

### Board Configuration in Arduino IDE

1. **Download and Install Arduino IDE** (version 2.0 or newer recommended) from [arduino.cc](https://www.arduino.cc).
2. Add the ESP32 Board Manager Link:
   * Go to **File > Preferences**.
   * Under **Additional Boards Manager URLs**, paste this URL:
     ```text
     https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
     ```
3. Install ESP32 Platform:
   * Go to **Tools > Board > Boards Manager...**
   * Search for `esp32` and install the package by **Espressif Systems**.
4. Select your Board:
   * Go to **Tools > Board > ESP32 Arduino** and select **ESP32 Dev Module** (or your matching board model).

### Installing Required Libraries

Go to **Sketch > Include Library > Manage Libraries...**, then search for and install:

1. **DHT Sensor Library** by *Adafruit* (also install **Adafruit Unified Sensor** if prompted).
2. **PubSubClient** by *Nick O'Leary* (for MQTT connectivity).
3. **ArduinoJson** by *Benoit Blanchon* (for serializing telemetry JSON payloads).

### Firmware Configuration & Uploading

1. Open `arduino_code/esp32_smart_agriculture.ino` in the Arduino IDE.
2. Edit lines 24-25 with your actual Wi-Fi SSID and password:
   ```cpp
   const char* ssid = "Your_SSID";
   const char* password = "Your_PASSWORD";
   ```
3. Connect your ESP32 board to your laptop using a micro-USB/USB-C data cable.
4. Select the matching COM Port under **Tools > Port**.
5. Click the **Upload** arrow button in the toolbar.
6. Open the **Serial Monitor** (**Tools > Serial Monitor**), set the baud rate to **115200**, and verify the sensor logs and Wi-Fi connection progress.
