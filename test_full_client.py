import socket
import json
import numpy as np
import tensorflow as tf
import time

class FullClient:
    """Full model client for testing FL aggregation"""
    def __init__(self, device_id, model_path, server_host='localhost', server_port=8080):
        self.device_id = device_id
        self.server_host = server_host
        self.server_port = server_port
        self.model = tf.keras.models.load_model(model_path, compile=False)
        self.model.compile(optimizer='adam', loss='mse')
    
    def connect_to_server(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((self.server_host, self.server_port))
        
        msg = {'type': 'register', 'device': self.device_id, 'edge_device': False}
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
        return response['round']
    
    def send_update(self, weights, num_samples):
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
    
    def run(self, X_train=None, y_train=None, rounds=3):
        print(f"Full Client {self.device_id} starting...")
        
        round_num = self.connect_to_server()
        print(f"[OK] Connected (Round {round_num})")
        
        for r in range(rounds):
            print(f"\nRound {r+1}/{rounds}")
            
            if X_train is not None and y_train is not None:
                # Real training on data
                self.model.fit(X_train, y_train, epochs=1, verbose=0, batch_size=32)
                weights = self.model.get_weights()
            else:
                # Fallback: simulate training with noise
                weights = self.model.get_weights()
                weights = [w + np.random.normal(0, 0.001, w.shape) for w in weights]
            
            status = self.send_update(weights, len(X_train) if X_train is not None else 100)
            print(f"[OK] Update sent: {status}")
            time.sleep(5)

if __name__ == "__main__":
    import sys
    sys.path.append('..')
    from utils.traffic_generator import generate_realistic_traffic, create_sequences
    
    # Generate realistic traffic data
    print("Generating realistic traffic data...")
    df = generate_realistic_traffic(num_samples=200, seed=43)
    X, y = create_sequences(df, seq_len=10)
    print(f"Generated {len(X)} traffic sequences")
    
    model_path = r'c:\Users\maxch\MaxProjects\NLP\best_model.h5'
    client = FullClient("cloud_001", model_path)
    client.run(X[:50], y[:50], rounds=3)
