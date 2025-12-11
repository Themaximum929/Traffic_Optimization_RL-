import socket
import json
import time
from threading import Thread

def test_server_connection():
    """Test basic server connectivity"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect(('localhost', 5000))
        
        msg = {'type': 'register', 'device': 'test_device'}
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
        
        print(f"✓ Server responded: Round {response['round']}, Weights: {len(response['weights'])} layers")
        return True
    except Exception as e:
        print(f"✗ Connection failed: {e}")
        return False

def start_server_background():
    """Start server in background for testing"""
    import sys
    sys.path.insert(0, 'server')
    from fl_server import FederatedServer
    
    model_path = r'c:\Users\maxch\MaxProjects\NLP\best_model.h5'
    server = FederatedServer(model_path)
    server.start()

if __name__ == "__main__":
    print("Starting FL Server in background...")
    Thread(target=start_server_background, daemon=True).start()
    time.sleep(2)
    
    print("\nTesting server connection...")
    test_server_connection()
