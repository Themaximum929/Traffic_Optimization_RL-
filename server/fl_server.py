import socket
import json
import numpy as np
import tensorflow as tf
from threading import Thread, Lock
import time

# Embedded privacy class
class DifferentialPrivacy:
    def __init__(self, epsilon=1.0, delta=1e-5):
        self.epsilon = epsilon
        self.delta = delta
        
    def add_noise(self, weights, sensitivity=1.0):
        sigma = np.sqrt(2 * np.log(1.25 / self.delta)) * sensitivity / self.epsilon
        return [w + np.random.normal(0, sigma, w.shape) for w in weights]
    
    def clip_gradients(self, weights, clip_norm=1.0):
        clipped = []
        for w in weights:
            norm = np.linalg.norm(w)
            if norm > clip_norm:
                clipped.append(w * clip_norm / norm)
            else:
                clipped.append(w)
        return clipped

class FederatedServer:
    def __init__(self, model_path, host='0.0.0.0', port=8080, use_privacy=True):
        self.model = tf.keras.models.load_model(model_path, compile=False)
        self.host = host
        self.port = port
        self.clients = {}
        self.client_updates = []
        self.edge_updates = []
        self.lock = Lock()
        self.round_num = 0
        self.use_privacy = use_privacy
        self.dp = DifferentialPrivacy(epsilon=1.0, delta=1e-5) if use_privacy else None
        self.metrics = {'rounds': [], 'privacy_budget': 0.0}
        
    def aggregate_weights(self, client_weights):
        """FedAvg with Differential Privacy"""
        if not client_weights:
            return None
        
        # Clip gradients for bounded sensitivity
        if self.use_privacy:
            client_weights = [self.dp.clip_gradients(w, clip_norm=1.0) for w in client_weights]
        
        # Average weights
        avg_weights = []
        for layer_idx in range(len(client_weights[0])):
            layer_weights = [w[layer_idx] for w in client_weights]
            avg_weights.append(np.mean(layer_weights, axis=0))
        
        # Add DP noise
        if self.use_privacy:
            avg_weights = self.dp.add_noise(avg_weights, sensitivity=1.0)
            self.metrics['privacy_budget'] += self.dp.epsilon
        
        return avg_weights
    
    def recv_json(self, conn):
        """Receive complete JSON message"""
        chunks = []
        while True:
            chunk = conn.recv(4096)
            if not chunk:
                break
            chunks.append(chunk)
            try:
                return json.loads(b''.join(chunks).decode())
            except json.JSONDecodeError:
                continue
        return None
    
    def handle_client(self, conn, addr):
        """Handle individual client connection"""
        conn_id = f"{addr[0]}:{addr[1]}"
        print(f"Client connected: {conn_id}")
        
        try:
            msg = self.recv_json(conn)
            if not msg:
                return
            
            if msg['type'] == 'register':
                device_id = msg['device']
                is_edge = msg.get('edge_device', False)
                self.clients[device_id] = {'status': 'active', 'edge': is_edge}
                
                response = {'type': 'model', 'round': self.round_num}
                conn.sendall(json.dumps(response).encode())
                conn.shutdown(socket.SHUT_WR)
                
            elif msg['type'] == 'update':
                device_id = msg.get('device_id', conn_id)
                with self.lock:
                    update = {
                        'device_id': device_id,
                        'weights': msg['weights'],
                        'samples': msg['samples']
                    }
                    # Store edge updates separately (they have different architecture)
                    if self.clients.get(device_id, {}).get('edge', False):
                        self.edge_updates.append(update)
                    else:
                        self.client_updates.append(update)
                
                conn.sendall(json.dumps({'status': 'received'}).encode())
                conn.shutdown(socket.SHUT_WR)
                
        except Exception as e:
            print(f"Error with {client_id}: {e}")
        finally:
            conn.close()
    
    def aggregation_round(self):
        """Perform one round of federated aggregation"""
        total_updates = len(self.client_updates) + len(self.edge_updates)
        if total_updates < 1:
            return
        
        print(f"\n=== Round {self.round_num} ===")
        print(f"Full clients: {len(self.client_updates)}, Edge clients: {len(self.edge_updates)}")
        
        # Only aggregate full model updates (edge updates stored for analytics)
        if len(self.client_updates) > 0:
            client_weights = [[np.array(w) for w in u['weights']] for u in self.client_updates]
            new_weights = self.aggregate_weights(client_weights)
            
            if new_weights:
                self.model.set_weights(new_weights)
                print("✓ Global model updated")
                if self.use_privacy:
                    print(f"  Privacy: ε={self.dp.epsilon}, Total ε={self.metrics['privacy_budget']:.2f}")
        
        if len(self.edge_updates) > 0:
            print(f"✓ Received {len(self.edge_updates)} edge device updates (stored for analysis)")
        
        self.metrics['rounds'].append({
            'round': self.round_num,
            'full_clients': len(self.client_updates),
            'edge_clients': len(self.edge_updates),
            'privacy_budget': self.metrics['privacy_budget']
        })
        
        self.client_updates.clear()
        self.edge_updates.clear()
        self.round_num += 1
    
    def start(self):
        """Start federated learning server"""
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.bind((self.host, self.port))
        server.listen(5)
        print(f"FL Server listening on {self.host}:{self.port}")
        
        def aggregation_loop():
            while True:
                time.sleep(30)
                self.aggregation_round()
        
        Thread(target=aggregation_loop, daemon=True).start()
        
        while True:
            conn, addr = server.accept()
            Thread(target=self.handle_client, args=(conn, addr)).start()

if __name__ == "__main__":
    from flask import Flask, jsonify
    from threading import Thread
    
    # Start FL server in background
    model_path = r'c:\Users\maxch\MaxProjects\NLP\best_model.h5'
    fl_server = FederatedServer(model_path)
    Thread(target=fl_server.start, daemon=True).start()
    
    # Start HTTP API for Android app
    app = Flask(__name__)
    
    @app.route('/traffic/status', methods=['GET'])
    def get_traffic_status():
        import random
        avg_speed = 45 + random.uniform(-10, 10)
        alert = avg_speed < 40
        
        return jsonify({
            'status': 'Heavy' if alert else 'Moderate',
            'avg_speed': round(avg_speed, 1),
            'vehicle_count': random.randint(20, 50),
            'prediction': 'Congestion expected in 15 min' if alert else 'Traffic flowing smoothly',
            'alert': alert
        })
    
    print("FL Server + HTTP API starting...")
    print("Server running on http://0.0.0.0:8080")
    print("Android app: Update SERVER_URL to http://YOUR_IP:8080")
    app.run(host='0.0.0.0', port=8080, threaded=True)
