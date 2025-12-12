"""EHT Tunnel FL Client - Eastern Harbour Crossing"""
import socket
import json
import numpy as np
import tensorflow as tf
import time

class EHTClient:
    def __init__(self, server_host='localhost', server_port=9000):
        self.server_host = server_host
        self.server_port = server_port
        self.device_id = 'EHT_Camera_01'
        self.tunnel = 'EHT'
        self.model = self.build_model()
        
    def build_model(self):
        """Load server model for weight extraction"""
        try:
            model = tf.keras.models.load_model(r'c:\Users\maxch\MaxProjects\NLP\best_model.h5', compile=False)
            print(f"Loaded server model with {len(model.get_weights())} weight tensors")
            return model
        except Exception as e:
            print(f"Error loading model: {e}")
            raise
    
    def generate_traffic_data(self):
        """Simulate EHT tunnel traffic with future predictions"""
        hour = time.localtime().tm_hour
        minute = time.localtime().tm_min
        
        # Current speed
        base_speed = 50 if 7 <= hour <= 9 or 17 <= hour <= 19 else 58
        current_speed = base_speed + np.random.uniform(-5, 5)
        
        # Predict 15 min ahead (approaching rush hour = slower)
        future_hour_15 = (hour * 60 + minute + 15) // 60
        approaching_rush = (future_hour_15 >= 7 and future_hour_15 <= 9) or (future_hour_15 >= 17 and future_hour_15 <= 19)
        pred_15 = current_speed - 3 if approaching_rush else current_speed - 1
        
        # Predict 30 min ahead
        future_hour_30 = (hour * 60 + minute + 30) // 60
        in_rush = (future_hour_30 >= 7 and future_hour_30 <= 9) or (future_hour_30 >= 17 and future_hour_30 <= 19)
        pred_30 = current_speed - 7 if in_rush else current_speed - 2
        
        return current_speed, pred_15, pred_30
    
    def get_model_updates(self):
        """Get model weights with small random perturbations (simulates local training)"""
        weights = self.model.get_weights()
        # Add small noise to simulate local training updates
        perturbed = [w + np.random.normal(0, 0.01, w.shape) for w in weights]
        return perturbed
    
    def send_update(self, weights, samples, current_speed, pred_15, pred_30):
        """Send FL update with future predictions to server"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((self.server_host, self.server_port))
            
            congestion = 'Heavy' if current_speed < 35 else 'Moderate' if current_speed < 45 else 'Light'
            
            message = {
                'type': 'update',
                'device_id': self.device_id,
                'tunnel': self.tunnel,
                'weights': [w.tolist() for w in weights],
                'samples': samples,
                'prediction': {
                    'speed': float(current_speed),
                    'predicted_15min': float(pred_15),
                    'predicted_30min': float(pred_30),
                    'congestion': congestion
                }
            }
            
            sock.sendall(json.dumps(message).encode())
            response = sock.recv(1024)
            sock.close()
            
            print(f"[{self.tunnel}] Now: {current_speed:.1f} km/h | +15min: {pred_15:.1f} | +30min: {pred_30:.1f} | {congestion}")
            return True
        except Exception as e:
            print(f"[{self.tunnel}] Error: {e}")
            return False
    
    def run(self):
        """Run FL client forever"""
        print(f"Starting {self.tunnel} FL Client...")
        print("Press Ctrl+C to stop.")
        
        round_num = 0
        try:
            while True:
                round_num += 1
                print(f"\n=== {self.tunnel} Round {round_num} ===")
                
                # Generate traffic data with future predictions
                current_speed, pred_15, pred_30 = self.generate_traffic_data()
                weights = self.get_model_updates()
                
                # Send update with predictions
                self.send_update(weights, 50, current_speed, pred_15, pred_30)
                
                time.sleep(30)  # Wait 30 seconds between rounds
        except KeyboardInterrupt:
            print(f"\n{self.tunnel} client stopped.")

if __name__ == "__main__":
    client = EHTClient(server_host='localhost', server_port=9000)
    client.run()
