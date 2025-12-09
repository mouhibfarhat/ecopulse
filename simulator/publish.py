import time
import requests
import random
import json
import os
from datetime import datetime

API_URL = "http://localhost:8000/ingest"
SPIKE_TRIGGER_FILE = os.path.join(os.path.dirname(__file__), "../sample_data/spike_trigger.txt")

def get_normal_data():
    return {
        "co2_level": random.uniform(400, 450),
        "pm25": random.uniform(5, 15),
        "energy_consumption": random.uniform(10, 15), # kW
        "temperature": random.uniform(20, 25),
        "humidity": random.uniform(40, 60)
    }

def get_spike_data():
    # Simulate Gabès-like pollution event
    return {
        "co2_level": random.uniform(1200, 2000), # Dangerous levels
        "pm25": random.uniform(50, 150), # Very poor air quality
        "energy_consumption": random.uniform(12, 18),
        "temperature": random.uniform(25, 30), # Maybe heat spike too
        "humidity": random.uniform(30, 50)
    }

def main():
    print(f"Starting Sensor Simulator... Target: {API_URL}")
    while True:
        try:
            if os.path.exists(SPIKE_TRIGGER_FILE):
                print("⚠️ SPIKE EVENT ACTIVE")
                data = get_spike_data()
            else:
                data = get_normal_data()
            
            data["timestamp"] = datetime.utcnow().isoformat()
            
            response = requests.post(API_URL, json=data)
            print(f"Sent: {data['co2_level']:.1f} ppm | Status: {response.status_code}")
            
        except Exception as e:
            print(f"Error sending data: {e}")
        
        time.sleep(2)

if __name__ == "__main__":
    main()
