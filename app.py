from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
import os
import secrets

app = Flask(__name__, template_folder='templates')
app.config['SECRET_KEY'] = secrets.token_hex(16)

# Configure Socket.IO with proper CORS and transport settings
socketio = SocketIO(
    app,
    cors_allowed_origins="*",
    async_mode='threading',
    ping_timeout=60,
    ping_interval=25,
    transports=['websocket', 'polling']
)

# Store the latest public key and shared secret for serving to clients
gateway_state = {
    'public_key': 'ML-KEM-768-PK-' + secrets.token_hex(16).upper(),
    'shared_secret': 'SEED-' + secrets.token_hex(16).upper()
}


@app.route('/')
def index():
    """Serve the main dashboard"""
    return render_template('index.html')


@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'message': 'QuantumLight Gateway is running'}), 200


@app.route('/api/data', methods=['POST'])
def receive_telemetry():
    """
    Receive telemetry data from sensor simulator and emit via Socket.IO.
    Expected JSON payload:
    {
        'node_id': str,
        'ciphertext': str (hex),
        'plaintext': str,
        'latency': float
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No JSON payload'}), 400
        
        # Validate required fields
        required_fields = ['node_id', 'ciphertext', 'plaintext', 'latency']
        if not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Enrich the data with gateway state
        telemetry_payload = {
            'node_id': data['node_id'],
            'ciphertext': data['ciphertext'],
            'plaintext': data['plaintext'],
            'latency': data['latency'],
            'public_key': gateway_state['public_key'],
            'shared_secret': gateway_state['shared_secret']
        }
        
        # Emit the telemetry event to all connected clients
        socketio.emit('new_telemetry', telemetry_payload, namespace='/')
        
        print(f"[GATEWAY] Received telemetry from {data['node_id']}")
        print(f"           → Broadcasted to dashboard via Socket.IO")
        
        return jsonify({'status': 'success', 'message': 'Telemetry received and broadcasted'}), 200
    
    except Exception as e:
        print(f"[ERROR] {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/gateway-state', methods=['GET'])
def get_gateway_state():
    """Return current gateway public key and shared secret"""
    return jsonify(gateway_state), 200


@socketio.on('connect')
def handle_connect():
    print(f"[GATEWAY] ✓ Dashboard client connected (Socket.IO)")


@socketio.on('disconnect')
def handle_disconnect():
    print(f"[GATEWAY] ✗ Dashboard client disconnected")


if __name__ == '__main__':
    print("=" * 60)
    print("QuantumLight PQC Migration Gateway - Core V2")
    print("=" * 60)
    print("[SYSTEM] Initializing Flask + Socket.IO server...")
    print(f"[GATEWAY] Public Key: {gateway_state['public_key']}")
    print(f"[GATEWAY] Shared Secret: {gateway_state['shared_secret']}")
    print("[SYSTEM] Starting server on http://127.0.0.1:5000")
    print()
    print("📋 NEXT STEPS:")
    print("  1. Open browser: http://localhost:5000")
    print("  2. Run sensor_sim.py in another terminal")
    print("  3. Watch real-time data stream in dashboard")
    print()
    print("=" * 60)
    
    socketio.run(app, host='127.0.0.1', port=5000, debug=True, allow_unsafe_werkzeug=True)
