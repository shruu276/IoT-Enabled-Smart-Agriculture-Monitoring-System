import time
import math
import random
import csv
import os
from datetime import datetime
import threading

class AgricultureSimulator(threading.Thread):
  def __init__(self, log_interval=5, data_dir="data"):
    super().__init__()
    self.daemon = True
    self.log_interval = log_interval
    self.data_dir = data_dir
    self.csv_path = os.path.join(data_dir, "sensor_log.csv")

    # Initial sensor values (ESP32 style 12-bit ADC: 0 to 4095)
    self.soil_moisture = 1800  # Moderate soil (wet is <1000, dry is >2200)
    self.temperature = 26.5
    self.humidity = 60.0
    self.light_intensity = 1500
    self.water_level = 3200    # Tank full (critical low is <800)
    
    # States
    self.pump_state = False
    self.grow_light_state = False
    self.control_mode = "AUTO" # "AUTO" or "MANUAL"
    
    # Simulation overrides
    self.weather_condition = "NORMAL" # "NORMAL", "HEATWAVE", "RAIN"
    
    # System logs buffer for the web terminal (holds last 30 logs)
    self.logs = []
    self.lock = threading.Lock()

    # Constants & Thresholds
    self.SOIL_DRY_THRESHOLD = 2200
    self.SOIL_WET_THRESHOLD = 1000
    self.WATER_LOW_THRESHOLD = 800

    # Ensure data dir exists
    if not os.path.exists(self.data_dir):
      os.makedirs(self.data_dir)

    # Initialize CSV header if not exists
    if not os.path.exists(self.csv_path):
      with open(self.csv_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["Timestamp", "Temperature (°C)", "Humidity (%)", "Soil Moisture (ADC)", "Light Intensity (ADC)", "Water Level (ADC)", "Pump State", "Control Mode"])

    self.add_log("System", "Simulator initialized successfully. Ready to generate telemetry.")

  def add_log(self, source, message):
    timestamp = datetime.now().strftime("%H:%M:%S")
    log_entry = f"[{timestamp}] [{source}] {message}"
    with self.lock:
      self.logs.append(log_entry)
      if len(self.logs) > 30:
        self.logs.pop(0)
    print(log_entry)

  def get_logs(self):
    with self.lock:
      return list(self.logs)

  def set_pump(self, state, reason):
    if self.pump_state != state:
      self.pump_state = state
      self.add_log("Actuator", f"Pump turned {'ON' if state else 'OFF'} | Reason: {reason}")

  def set_control_mode(self, mode):
    if mode in ["AUTO", "MANUAL"]:
      self.control_mode = mode
      self.add_log("System", f"Control mode changed to {mode}")

  def refill_tank(self):
    self.water_level = 3800
    self.add_log("UserAction", "Water reservoir refilled to maximum capacity.")

  def set_weather(self, condition):
    if condition in ["NORMAL", "HEATWAVE", "RAIN"]:
      self.weather_condition = condition
      self.add_log("Environment", f"Weather simulation set to: {condition}")

  def get_telemetry(self):
    return {
      "temp": round(self.temperature, 1),
      "hum": round(self.humidity, 1),
      "soil": int(self.soil_moisture),
      "light": int(self.light_intensity),
      "water": int(self.water_level),
      "pump": "ON" if self.pump_state else "OFF",
      "light_led": "ON" if self.grow_light_state else "OFF",
      "mode": self.control_mode,
      "weather": self.weather_condition,
      "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

  def run(self):
    last_log_time = time.time()
    
    while True:
      # Time-of-day calculation for diurnal cycles
      now = datetime.now()
      hour = now.hour + now.minute / 60.0
      
      # 1. Simulate Light Intensity (diurnal curve + noise)
      # Light peak at 13:00 (1 PM)
      light_base = 2000 * (math.sin((hour - 7) * math.pi / 12) + 1.0) / 2.0
      if hour < 6 or hour > 19:
        light_base = 100  # Night level
      self.light_intensity = max(50, min(4095, light_base + random.uniform(-100, 100)))

      # 2. Simulate Temperature & Humidity based on weather condition
      if self.weather_condition == "HEATWAVE":
        temp_target = 39.0 + random.uniform(-1.0, 1.0)
        hum_target = 25.0 + random.uniform(-3.0, 3.0)
        # Fast dry-out rate
        soil_drying_rate = 35.0
      elif self.weather_condition == "RAIN":
        temp_target = 18.0 + random.uniform(-0.5, 0.5)
        hum_target = 90.0 + random.uniform(-2.0, 2.0)
        soil_drying_rate = -80.0 # Wetting from rain
        # Reservoir naturally fills in rain
        self.water_level = min(4000, self.water_level + random.uniform(50, 150))
      else: # NORMAL
        # Diurnal temp cycle (Peak temp at 15:00)
        temp_target = 25.0 + 7.0 * math.sin((hour - 9) * math.pi / 12) + random.uniform(-0.5, 0.5)
        # Humidity is roughly inverse of temperature
        hum_target = 75.0 - 20.0 * math.sin((hour - 9) * math.pi / 12) + random.uniform(-2.0, 2.0)
        soil_drying_rate = 12.0

      # Smooth transition to target temperature and humidity
      self.temperature += (temp_target - self.temperature) * 0.1
      self.humidity += (hum_target - self.humidity) * 0.1

      # 3. Simulate Water Level and Soil Moisture under Pump Operation
      if self.pump_state:
        # Pump is running, reduce water supply level
        self.water_level = max(0, self.water_level - random.uniform(30, 60))
        # Soil moisture increases (ADC reading goes DOWN as it gets wetter)
        self.soil_moisture = max(400, self.soil_moisture - random.uniform(100, 180))
        
        if self.water_level == 0:
          self.set_pump(False, "Water supply tank completely empty!")
      else:
        # Pump is OFF, soil dries up (ADC reading goes UP)
        self.soil_moisture = min(4095, self.soil_moisture + random.uniform(0.5, 1.5) * soil_drying_rate)

      # 4. Automation Rules (Activated when in AUTO mode)
      if self.control_mode == "AUTO":
        if self.water_level < self.WATER_LOW_THRESHOLD:
          # Low water warning, turn off pump
          if self.pump_state:
            self.set_pump(False, "Auto Shutdown: Source water tank critical level (<800 ADC)")
        elif self.soil_moisture > self.SOIL_DRY_THRESHOLD:
          # Soil is dry (ADC > 2200)
          if not self.pump_state:
            self.set_pump(True, f"Soil dry ({int(self.soil_moisture)} ADC > {self.SOIL_DRY_THRESHOLD})")
        elif self.soil_moisture < self.SOIL_WET_THRESHOLD:
          # Soil is wet (ADC < 1000)
          if self.pump_state:
            self.set_pump(False, f"Soil wet ({int(self.soil_moisture)} ADC < {self.SOIL_WET_THRESHOLD})")
            
        # Grow Light Automation
        if self.light_intensity < 500:
          if not self.grow_light_state:
            self.grow_light_state = True
            self.add_log("Actuator", f"Grow Light turned ON | Reason: Low Ambient Light ({int(self.light_intensity)} ADC)")
        else:
          if self.grow_light_state:
            self.grow_light_state = False
            self.add_log("Actuator", f"Grow Light turned OFF | Reason: Sufficient Ambient Light ({int(self.light_intensity)} ADC)")

      # 5. Alert Trigger Logs
      if self.soil_moisture > 3000:
        self.add_log("WARNING", "Moisture level dangerously low! Plants under severe drought stress.")
      if self.temperature > 37.0:
        self.add_log("WARNING", f"Extreme heat detected: {round(self.temperature, 1)}°C. Triggering cooling ventilation.")
      if self.water_level < self.WATER_LOW_THRESHOLD:
        self.add_log("CRITICAL", "Water supply reservoir critically low. Please refill!")

      # 6. Periodically log to CSV
      current_time = time.time()
      if current_time - last_log_time >= self.log_interval:
        last_log_time = current_time
        try:
          with open(self.csv_path, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
              datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
              round(self.temperature, 1),
              round(self.humidity, 1),
              int(self.soil_moisture),
              int(self.light_intensity),
              int(self.water_level),
              "ON" if self.pump_state else "OFF",
              self.control_mode
            ])
        except Exception as e:
          print(f"Error logging to CSV: {e}")

      time.sleep(2) # Run simulation step every 2 seconds
