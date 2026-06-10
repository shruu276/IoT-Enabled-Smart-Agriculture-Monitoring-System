import os
import sys
from flask import Flask, render_template, jsonify, request, send_file
from python_simulation.simulator import AgricultureSimulator

app = Flask(__name__)

# Initialize the global simulator instance
# Data will log to C:\Users\Admin\.gemini\antigravity\scratch\IoT-Smart-Agriculture-Monitoring-System\data\sensor_log.csv
sim = AgricultureSimulator(log_interval=5, data_dir="data")

@app.route('/')
def index():
  return render_template('index.html')

@app.route('/api/data', methods=['GET'])
def get_data():
  return jsonify(sim.get_telemetry())

@app.route('/api/logs', methods=['GET'])
def get_logs():
  return jsonify({"logs": sim.get_logs()})

@app.route('/api/control', methods=['POST'])
def control_pump():
  data = request.get_json() or {}
  
  if "mode" in data:
    mode = data["mode"].upper()
    if mode in ["AUTO", "MANUAL"]:
      sim.set_control_mode(mode)
  
  if "pump" in data and sim.control_mode == "MANUAL":
    pump_cmd = data["pump"].upper()
    if pump_cmd == "ON":
      sim.set_pump(True, "User override from dashboard")
    elif pump_cmd == "OFF":
      sim.set_pump(False, "User override from dashboard")
      
  if "light_led" in data and sim.control_mode == "MANUAL":
    light_cmd = data["light_led"].upper()
    if light_cmd == "ON" and not sim.grow_light_state:
      sim.grow_light_state = True
      sim.add_log("Actuator", "Grow Light turned ON | Manual override")
    elif light_cmd == "OFF" and sim.grow_light_state:
      sim.grow_light_state = False
      sim.add_log("Actuator", "Grow Light turned OFF | Manual override")
      
  return jsonify(sim.get_telemetry())

@app.route('/api/refill', methods=['POST'])
def refill_tank():
  sim.refill_tank()
  return jsonify(sim.get_telemetry())

@app.route('/api/weather', methods=['POST'])
def change_weather():
  data = request.get_json() or {}
  if "weather" in data:
    weather = data["weather"].upper()
    if weather in ["NORMAL", "HEATWAVE", "RAIN"]:
      sim.set_weather(weather)
  return jsonify(sim.get_telemetry())

@app.route('/api/download_csv', methods=['GET'])
def download_csv():
  if os.path.exists(sim.csv_path):
    return send_file(sim.csv_path, mimetype='text/csv', as_attachment=True, download_name='sensor_log.csv')
  else:
    return jsonify({"error": "Log file not found"}), 404

def main():
  # Start the background simulator thread
  sim.add_log("System", "Starting simulator background thread...")
  sim.start()
  
  # Run the Flask web server
  port = int(os.environ.get("PORT", 5000))
  sim.add_log("System", f"Starting Flask dashboard server on http://127.0.0.1:{port}")
  
  # debug=False because debug=True spawns a child thread (reloader) that starts the simulator twice!
  app.run(host='127.0.0.1', port=port, debug=False)

if __name__ == '__main__':
  main()
