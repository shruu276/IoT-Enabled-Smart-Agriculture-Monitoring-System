#!/usr/bin/env python3
"""
mqtt_subscriber.py
------------------
A standalone Python script demonstrating MQTT subscription.
Connects to the public HiveMQ broker, subscribes to the SmartAgri IoT topics,
and prints incoming telemetry and status payloads in real time.

Usage:
  python python_simulation/mqtt_subscriber.py
"""

import sys
import json

try:
  import paho.mqtt.client as mqtt
except ImportError:
  print("Error: paho-mqtt library is missing. Install it using: pip install paho-mqtt")
  sys.exit(1)

# MQTT Settings
BROKER = "broker.hivemq.com"
PORT = 1883
TOPICS = [
  ("farm/node1/data", 0),   # Telemetry JSON readings
  ("farm/node1/status", 0)  # Pump & LED active logs
]

# Callback when the client connects to the broker
def on_connect(client, userdata, flags, rc):
  if rc == 0:
    print(f"Successfully connected to MQTT Broker: {BROKER}")
    # Subscribe to multiple topics
    client.subscribe(TOPICS)
    print("Subscribed to topics:")
    for topic, qos in TOPICS:
      print(f"  - {topic}")
    print("\nListening for data... Press Ctrl+C to exit.\n" + "="*50)
  else:
    print(f"Connection failed with error code: {rc}")

# Callback when a message is received from the broker
def on_message(client, userdata, msg):
  topic = msg.topic
  payload = msg.payload.decode('utf-8')
  
  print(f"\n[RECEIVED] Topic: {topic}")
  
  # Try to pretty-print if payload is JSON
  try:
    data = json.loads(payload)
    pretty_json = json.dumps(data, indent=2)
    print(pretty_json)
  except json.JSONDecodeError:
    # Print raw string if not JSON
    print(f"Raw Status: {payload}")
  
  print("-"*50)

def main():
  client = mqtt.Client()
  client.on_connect = on_connect
  client.on_message = on_message

  print(f"Connecting to broker: {BROKER}:{PORT}...")
  
  try:
    client.connect(BROKER, PORT, keepalive=60)
    # Loop block starting background thread listeners
    client.loop_forever()
  except KeyboardInterrupt:
    print("\nDisconnecting from broker... Goodbye!")
    client.disconnect()
  except Exception as e:
    print(f"\nMQTT Connection Error: {e}")

if __name__ == '__main__':
  main()
