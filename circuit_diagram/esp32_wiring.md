# Hardware Wiring and Connections - ESP32 Smart Agriculture

This document outlines the wiring schematic and connections for the physical hardware build of the **IoT-Enabled Smart Agriculture Monitoring System** using an **ESP32 DevKit V1**.

---

## 1. ESP32 Pin Allocation Map

| Sensor / Module | Sensor Pin | ESP32 GPIO | Description |
| :--- | :--- | :--- | :--- |
| **DHT22 Sensor** | VCC | 3.3V | Power Supply (3.3V) |
| | GND | GND | Ground Connection |
| | DATA | **GPIO 4** | Digital Input (Requires 10kΩ pull-up to 3.3V) |
| **Soil Moisture** | VCC | 3.3V | Capacitive probe power |
| | GND | GND | Ground Connection |
| | A0 (Analog) | **GPIO 34** | Analog Input (ADC1_CH6) |
| **LDR Sensor** | VCC | 3.3V | Voltage Divider supply |
| | GND (via 10kΩ) | GND | Ground Reference |
| | A0 (Analog) | **GPIO 35** | Analog Input (ADC1_CH7) |
| **Water Level** | VCC | 3.3V | Probe Power |
| | GND | GND | Ground Connection |
| | A0 (Analog) | **GPIO 32** | Analog Input (ADC1_CH4) |
| **5V Relay Module**| VCC | 5V / VIN | Relay Optocoupler VCC (Needs 5V for coil trigger) |
| | GND | GND | Common ground reference |
| | IN (Trigger) | **GPIO 25** | Digital Output (Low triggers pump on active-low relay) |

---

## 2. Text-Based Wiring Diagram

```text
                     +---------------------------------------+
                     |             ESP32 Board               |
                     |                                       |
  [ 5V USB / VIN ] --+-- (5V)                   (3.3V) --+---+-- [ 3.3V Bus ]
                     |                                   |   |
  [ GND Common ] ----+-- (GND)                 (GPIO 4) -+   |
                     |                            |          | (10k Pull-up)
                     |                         (GPIO 34) ----+-- [ DHT22 Data ]
                     |                         (GPIO 35) ----+-- [ Soil Moisture A0 ]
                     |                         (GPIO 32) ----+-- [ LDR Analog Out ]
                     |                         (GPIO 25) ----+-- [ Water Level A0 ]
                     |                                       |
                     +------------------+--------------------+
                                        |
                                        | (GPIO 25 Trigger)
                                        v
                            +-----------------------+
                            |     5V Relay Board    |
                            |   (Opto-Isolated)     |
                            +-----------+-----------+
                                        |
                            +-----------+-----------+
                            |     Relay Contacts    |
                            |   (Normally Open)     |
                            +-----+-----------+-----+
                                  |           |
                           [ Pump VCC ]   [ Pump GND ]
                                  |           |
                                  +--[ Pump ]-+
```

---

## 3. Circuit Explanation & Safety Notes

### Opto-Isolation Protection
The water pump motor is an inductive load that generates electrical noise and flyback voltage when switched on or off. We recommend using an **opto-isolated 5V relay module**. By keeping the relay coil powered by a separate power line (VIN or 5V VCC) and triggering it through an internal optocoupler LED connected to GPIO 25, you isolate the ESP32 microcontroller from power surges.

### Capacitive Soil Moisture Sensor (v1.2 or v2.0)
Always prefer **capacitive soil moisture probes** over cheap resistive ones (with two exposed metal forks). Resistive sensors suffer from fast electrochemical electrolysis, destroying the sensor coating within weeks in damp soil. Capacitive probes measure changes in soil dielectric permittivity and are completely insulated, providing long-term field stability.

### LDR (Light Dependent Resistor) Voltage Divider
To measure light using a bare photoresistor (LDR):
1. Connect one leg of the LDR to **3.3V**.
2. Connect the other leg of the LDR to ESP32 **GPIO 35**.
3. Connect a **10kΩ static resistor** from **GPIO 35** to **GND**.
This forms a voltage divider. As sunlight brightness increases, the LDR's resistance decreases, and the voltage read at GPIO 35 increases towards 3.3V (ADC value close to 4095).
