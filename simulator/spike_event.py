import os
import sys

SPIKE_TRIGGER_FILE = os.path.join(os.path.dirname(__file__), "../sample_data/spike_trigger.txt")

def trigger_spike():
    with open(SPIKE_TRIGGER_FILE, "w") as f:
        f.write("ACTIVE")
    print(f"🔥 Spike event TRIGGERED! File created at {SPIKE_TRIGGER_FILE}")

def mitigate_spike():
    if os.path.exists(SPIKE_TRIGGER_FILE):
        os.remove(SPIKE_TRIGGER_FILE)
        print(f"✅ Spike event MITIGATED! File removed.")
    else:
        print("No active spike to mitigate.")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "mitigate":
        mitigate_spike()
    else:
        trigger_spike()
