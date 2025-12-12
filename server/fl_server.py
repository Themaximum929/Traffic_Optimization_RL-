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
    def __init__(self, model_path, host='0.0.0.0', port=9000, use_privacy=True):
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
        # Tunnel predictions (CHT, WHT, EHT) with future forecasts
        self.tunnel_predictions = {
            'CHT': {
                'current_speed': 50.0, 
                'predicted_15min': 48.0,
                'predicted_30min': 45.0,
                'congestion': 'Moderate', 
                'trend': 'declining',
                'last_update': time.time()
            },
            'WHT': {
                'current_speed': 45.0,
                'predicted_15min': 42.0,
                'predicted_30min': 38.0,
                'congestion': 'Moderate',
                'trend': 'declining',
                'last_update': time.time()
            },
            'EHT': {
                'current_speed': 55.0,
                'predicted_15min': 54.0,
                'predicted_30min': 53.0,
                'congestion': 'Light',
                'trend': 'stable',
                'last_update': time.time()
            }
        }
        # User personalization data (user_id -> tunnel preferences)
        self.user_profiles = {}
        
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
                tunnel = msg.get('tunnel', 'CHT')  # CHT, WHT, or EHT
                prediction = msg.get('prediction', {})
                
                with self.lock:
                    update = {
                        'device_id': device_id,
                        'weights': msg['weights'],
                        'samples': msg['samples'],
                        'tunnel': tunnel
                    }
                    # Check if this is an edge device (Arduino) by weight count
                    is_edge = len(msg['weights']) < 10  # Arduino sends 2, full model has 37
                    if is_edge:
                        self.edge_updates.append(update)
                    else:
                        self.client_updates.append(update)
                    
                    # Update tunnel predictions with future forecasts
                    if prediction and tunnel in self.tunnel_predictions:
                        current = prediction.get('speed', 50.0)
                        pred_15 = prediction.get('predicted_15min', current - 2)
                        pred_30 = prediction.get('predicted_30min', current - 5)
                        
                        # Determine trend
                        if pred_30 < current - 5:
                            trend = 'declining'
                        elif pred_30 > current + 5:
                            trend = 'improving'
                        else:
                            trend = 'stable'
                        
                        self.tunnel_predictions[tunnel].update({
                            'current_speed': current,
                            'predicted_15min': pred_15,
                            'predicted_30min': pred_30,
                            'congestion': prediction.get('congestion', 'Moderate'),
                            'trend': trend,
                            'last_update': time.time()
                        })
                
                conn.sendall(json.dumps({'status': 'received'}).encode())
                conn.shutdown(socket.SHUT_WR)
                
        except Exception as e:
            print(f"Error with {conn_id}: {e}")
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
    from flask import Flask, jsonify, request
    from threading import Thread
    
    # Start FL server in background
    model_path = r'c:\Users\maxch\MaxProjects\NLP\best_model.h5'
    fl_server = FederatedServer(model_path)
    Thread(target=fl_server.start, daemon=True).start()
    
    # Start HTTP API for Android app
    app = Flask(__name__)
    
    @app.route('/traffic/status', methods=['GET'])
    def get_traffic_status():
        user_id = request.args.get('user_id', 'default')
        tunnels = fl_server.tunnel_predictions
        
        # Calculate current and future status
        avg_current = np.mean([t['current_speed'] for t in tunnels.values()])
        worst_tunnel = min(tunnels.items(), key=lambda x: x[1]['current_speed'])
        best_tunnel = max(tunnels.items(), key=lambda x: x[1]['current_speed'])
        
        # Find tunnel with best 30min prediction
        best_future = max(tunnels.items(), key=lambda x: x[1]['predicted_30min'])
        
        # Personalization: adjust recommendation based on user history
        user_pref = fl_server.user_profiles.get(user_id, {})
        if user_pref and any(k in user_pref for k in ['CHT', 'WHT', 'EHT']):
            # Get tunnel with most usage (excluding 'accuracy' dict)
            tunnel_counts = {k: v for k, v in user_pref.items() if k in ['CHT', 'WHT', 'EHT']}
            pref_tunnel = max(tunnel_counts.items(), key=lambda x: x[1])[0] if tunnel_counts else best_tunnel[0]
        else:
            pref_tunnel = best_tunnel[0]
        
        alert = worst_tunnel[1]['current_speed'] < 40
        
        return jsonify({
            'tunnels': {
                'CHT': {
                    'current_speed': tunnels['CHT']['current_speed'],
                    'predicted_15min': tunnels['CHT']['predicted_15min'],
                    'predicted_30min': tunnels['CHT']['predicted_30min'],
                    'status': tunnels['CHT']['congestion'],
                    'trend': tunnels['CHT']['trend']
                },
                'WHT': {
                    'current_speed': tunnels['WHT']['current_speed'],
                    'predicted_15min': tunnels['WHT']['predicted_15min'],
                    'predicted_30min': tunnels['WHT']['predicted_30min'],
                    'status': tunnels['WHT']['congestion'],
                    'trend': tunnels['WHT']['trend']
                },
                'EHT': {
                    'current_speed': tunnels['EHT']['current_speed'],
                    'predicted_15min': tunnels['EHT']['predicted_15min'],
                    'predicted_30min': tunnels['EHT']['predicted_30min'],
                    'status': tunnels['EHT']['congestion'],
                    'trend': tunnels['EHT']['trend']
                }
            },
            'recommended_now': best_tunnel[0],
            'recommended_30min': best_future[0],
            'personalized_recommendation': pref_tunnel,
            'avg_speed': round(avg_current, 1),
            'prediction': f'Now: {best_tunnel[0]} ({best_tunnel[1]["current_speed"]:.1f} km/h). In 30min: {best_future[0]} ({best_future[1]["predicted_30min"]:.1f} km/h)',
            'alert': alert,
            'alert_message': f'{worst_tunnel[0]} congestion detected!' if alert else 'All tunnels flowing'
        })
    
    @app.route('/traffic/personalize', methods=['POST'])
    def update_personalization():
        """Update user's personalized model with actual travel experience"""
        data = request.get_json()
        user_id = data.get('user_id', 'default')
        tunnel = data.get('tunnel')
        predicted_time = data.get('predicted_time')
        actual_time = data.get('actual_time')
        
        # Initialize user profile if not exists
        if user_id not in fl_server.user_profiles:
            fl_server.user_profiles[user_id] = {'CHT': 0, 'WHT': 0, 'EHT': 0, 'accuracy': {}}
        
        # Update user's tunnel preference based on accuracy
        if tunnel:
            fl_server.user_profiles[user_id][tunnel] += 1
            
            # Track prediction accuracy
            if predicted_time and actual_time:
                error = abs(predicted_time - actual_time)
                if tunnel not in fl_server.user_profiles[user_id]['accuracy']:
                    fl_server.user_profiles[user_id]['accuracy'][tunnel] = []
                fl_server.user_profiles[user_id]['accuracy'][tunnel].append(error)
        
        return jsonify({
            'status': 'updated',
            'user_profile': fl_server.user_profiles[user_id]
        })
    
    print("="*60)
    print("FL Server + HTTP API starting...")
    print("FL Server (socket): 0.0.0.0:9000")
    print("HTTP API: http://0.0.0.0:8888")
    print("Features: Future Prediction + User Personalization")
    print("Android Emulator: http://10.0.2.2:8888")
    print("Real Device: http://192.168.1.35:8888")
    print("="*60)
    app.run(host='0.0.0.0', port=8888, threaded=True)
