import requests
import time
import random
import secrets
from datetime import datetime

# Configuration
GATEWAY_URL = "http://127.0.0.1:5000/api/data"
POLL_INTERVAL = 4  # seconds


def generate_mock_ml_kem_shared_secret():
    """Generate a mock ML-KEM shared secret (32 bytes / 64 hex chars)"""
    return secrets.token_hex(32)


def generate_mock_ciphertext():
    """Generate a mock ciphertext that looks like encrypted data"""
    # ML-KEM-768 ciphertext is typically 1088 bytes
    return secrets.token_hex(1088 // 2)


def generate_mock_plaintext():
    """Generate mock plaintext with temperature and humidity data"""
    temperature = round(20 + random.uniform(-5, 15), 2)
    humidity = round(30 + random.uniform(-10, 40), 1)
    return f"TEMP={temperature}°C|HUM={humidity}%|TS={datetime.now().isoformat()}"


def generate_mock_latency():
    """Generate a mock handshake latency in milliseconds"""
    return round(random.uniform(5, 15), 2)


def generate_mock_node_id():
    """Generate a mock IoT node ID"""
    nodes = ["IOT-NODE-001", "IOT-NODE-002", "IOT-NODE-003", "SENSOR-ARRAY-A", "DEVICE-B"]
    return random.choice(nodes)


def send_telemetry():
    """Send a single telemetry payload to the gateway"""
    payload = {
        'node_id': generate_mock_node_id(),
        'ciphertext': generate_mock_ciphertext(),
        'plaintext': generate_mock_plaintext(),
        'latency': generate_mock_latency()
    }
    
    try:
        response = requests.post(GATEWAY_URL, json=payload, timeout=5)
        
        if response.status_code == 200:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] ✓ Sent telemetry from {payload['node_id']}")
            print(f"    Latency: {payload['latency']} ms | Data: {payload['plaintext']}")
        else:
            print(f"[ERROR] Failed to send telemetry: HTTP {response.status_code}")
            print(f"    Response: {response.text}")
    
    except requests.exceptions.ConnectionError:
        print(f"[ERROR] Connection refused. Is the gateway running at {GATEWAY_URL}?")
    except requests.exceptions.Timeout:
        print(f"[ERROR] Request timeout")
    except Exception as e:
        print(f"[ERROR] {str(e)}")


def main():
    """Main sensor simulation loop"""
    print("=" * 70)
    print("QuantumLight IoT Sensor Simulator")
    print("=" * 70)
    print(f"[SENSOR] Targeting gateway: {GATEWAY_URL}")
    print(f"[SENSOR] Poll interval: {POLL_INTERVAL} seconds")
    print("[SENSOR] Starting sensor data transmission...")
    print("=" * 70)
    print()
    
    try:
        iteration = 0
        while True:
            iteration += 1
            print(f"[CYCLE {iteration}] Generating telemetry payload...")
            send_telemetry()
            print(f"[SENSOR] Waiting {POLL_INTERVAL} seconds before next transmission...\n")
            time.sleep(POLL_INTERVAL)
    
    except KeyboardInterrupt:
        print("\n" + "=" * 70)
        print("[SENSOR] Simulation stopped by user")
        print("=" * 70)


if __name__ == '__main__':
    main()
