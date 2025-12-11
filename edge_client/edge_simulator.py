import socket
import json
import numpy as np
import tensorflow as tf
import time

class EdgeClient:
    def __init__(self, device_id, server_host='localhost', server_port=8080, use_small_model=True):
        self.device_id = device_id
        self.server_host = server_host
        self.server_port = server_port
        self.model = None
        self.use_small_model = use_small_model
        
    def build_edge_model(self):
        """Build small LSTM model for Arduino (fits in 256KB)"""
        model = tf.keras.Sequential([
            tf.keras.layers.LSTM(32, input_shape=(10, 6)),
            tf.keras.layers.Dense(16, activation='relu'),
            tf.keras.layers.Dense(1)
        ])
        model.compile(optimizer='adam', loss='mse')
        return model
    
    def connect_to_server(self):
        """Register with FL server"""
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((self.server_host, self.server_port))
        
        msg = {'type': 'register', 'device': self.device_id, 'edge_device': self.use_small_model}
        sock.sendall(json.dumps(msg).encode())
        sock.shutdown(socket.SHUT_WR)
        
        chunks = []
        while True:
            chunk = sock.recv(8192)
            if not chunk:
                break
            chunks.append(chunk)
        response = json.loads(b''.join(chunks).decode())
        sock.close()
        
        if self.use_small_model:
            self.model = self.build_edge_model()
        
        return response['round']
    
    def local_training(self, X, y, epochs=1):
        """Train small edge model locally"""
        if self.model is None:
            return None
        
        self.model.fit(X, y, epochs=epochs, verbose=0, batch_size=16)
        return self.model.get_weights()
    
    def send_update(self, weights, num_samples):
        """Send model update to server"""
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((self.server_host, self.server_port))
        
        msg = {
            'type': 'update',
            'device_id': self.device_id,
            'weights': [w.tolist() for w in weights],
            'samples': num_samples
        }
        sock.sendall(json.dumps(msg).encode())
        sock.shutdown(socket.SHUT_WR)
        
        chunks = []
        while True:
            chunk = sock.recv(1024)
            if not chunk:
                break
            chunks.append(chunk)
        response = json.loads(b''.join(chunks).decode())
        sock.close()
        return response['status']
    
    def run(self, X_train, y_train, rounds=3):
        """Run federated learning client"""
        print(f"Edge Client {self.device_id} starting...")
        print(f"Mode: {'Small Edge Model' if self.use_small_model else 'Full Model'}")
        
        try:
            round_num = self.connect_to_server()
            print(f"[OK] Connected to server (Round {round_num})")
        except Exception as e:
            print(f"[FAIL] Connection error: {e}")
            return
        
        for r in range(rounds):
            print(f"\nRound {r+1}/{rounds}")
            
            updated_weights = self.local_training(X_train, y_train, epochs=1)
            
            if updated_weights:
                try:
                    status = self.send_update(updated_weights, len(X_train))
                    print(f"[OK] Update sent: {status}")
                except Exception as e:
                    print(f"[FAIL] Send error: {e}")
            
            time.sleep(5)

if __name__ == "__main__":
    import sys
    sys.path.append('..')
    from utils.traffic_generator import generate_realistic_traffic, create_sequences
    
    # Generate realistic traffic data
    print("Generating realistic traffic data...")
    df = generate_realistic_traffic(num_samples=200, seed=42)
    X, y = create_sequences(df, seq_len=10)
    print(f"Generated {len(X)} traffic sequences")
    
    client = EdgeClient("arduino_001", use_small_model=True)
    client.run(X[:50], y[:50], rounds=3)
