"""CHT Arduino BLE Gateway - Receives data from Arduino and sends to FL server"""
import socket
import json
import serial
import time

class CHTArduinoGateway:
    def __init__(self, server_host='localhost', server_port=9000, arduino_port='COM3'):
        self.server_host = server_host
        self.server_port = server_port
        self.arduino_port = arduino_port
        self.device_id = 'CHT_Arduino_BLE33'
        self.tunnel = 'CHT'
        
    def connect_arduino(self):
        """Connect to Arduino via Serial"""
        try:
            ser = serial.Serial(self.arduino_port, 9600, timeout=1)
            time.sleep(2)  # Wait for Arduino to initialize
            print(f"Connected to Arduino on {self.arduino_port}")
            return ser
        except Exception as e:
            print(f"Error connecting to Arduino: {e}")
            return None
    
    def send_to_server(self, data):
        """Send traffic data with future predictions to FL server"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((self.server_host, self.server_port))
            
            # Simulate weights (Arduino doesn't send actual model weights)
            dummy_weights = [[0.1] * 10, [0.2] * 5]
            
            current_speed = data.get('speed', 50.0)
            pred_15 = data.get('predicted_15min', current_speed - 2)
            pred_30 = data.get('predicted_30min', current_speed - 5)
            
            message = {
                'type': 'update',
                'device_id': self.device_id,
                'tunnel': self.tunnel,
                'weights': dummy_weights,
                'samples': 50,
                'prediction': {
                    'speed': float(current_speed),
                    'predicted_15min': float(pred_15),
                    'predicted_30min': float(pred_30),
                    'congestion': data.get('congestion', 'Moderate')
                }
            }
            
            sock.sendall(json.dumps(message).encode())
            response = sock.recv(1024)
            sock.close()
            
            print(f"[{self.tunnel}] Now: {current_speed:.1f} | +15min: {pred_15:.1f} | +30min: {pred_30:.1f}")
            return True
        except Exception as e:
            print(f"[{self.tunnel}] Server error: {e}")
            return False
    
    def run(self):
        """Run gateway - read from Arduino and forward to server"""
        print(f"Starting {self.tunnel} Arduino Gateway...")
        print(f"Waiting for Arduino on {self.arduino_port}...")
        
        ser = self.connect_arduino()
        if not ser:
            print("Failed to connect to Arduino. Exiting.")
            return
        
        print("Gateway running. Press Ctrl+C to stop.")
        
        try:
            while True:
                if ser.in_waiting > 0:
                    line = ser.readline().decode('utf-8').strip()
                    print(f"Arduino: {line}")
                    
                    # Parse JSON from Arduino
                    try:
                        data = json.loads(line)
                        if 'speed' in data:
                            self.send_to_server(data)
                    except json.JSONDecodeError:
                        pass  # Ignore non-JSON lines
                
                time.sleep(0.1)
                
        except KeyboardInterrupt:
            print("\nGateway stopped.")
        finally:
            if ser:
                ser.close()

if __name__ == "__main__":
    # Update COM port based on your Arduino connection
    gateway = CHTArduinoGateway(
        server_host='localhost', 
        server_port=9000,
        arduino_port='COM3'  # Change to your Arduino port
    )
    gateway.run()
