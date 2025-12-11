import subprocess
import sys
import time
import socket
from pathlib import Path

def run_component(script_path, name):
    """Run a component in subprocess"""
    print(f"Starting {name}...")
    return subprocess.Popen([sys.executable, script_path], 
                           stdout=subprocess.PIPE, 
                           stderr=subprocess.PIPE)

def wait_for_server(host, port, timeout=10):
    """Wait for server to be ready"""
    start = time.time()
    while time.time() - start < timeout:
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            sock.connect((host, port))
            sock.close()
            return True
        except:
            time.sleep(0.5)
    return False

def main():
    base_path = Path(__file__).parent
    
    processes = []
    
    # 1. Convert model
    print("Step 1: Converting model to TFLite...")
    converter = base_path / "utils" / "model_converter.py"
    subprocess.run([sys.executable, str(converter)])
    
    time.sleep(2)
    
    # 2. Start FL server
    fl_server = base_path / "server" / "fl_server.py"
    processes.append(run_component(str(fl_server), "FL Server"))
    
    print("Waiting for FL Server to start...")
    if wait_for_server('localhost', 5000):
        print("[OK] FL Server ready")
    else:
        print("[FAIL] FL Server failed to start")
        return
    
    # 3. Start notification server
    notif_server = base_path / "server" / "notification_server.py"
    processes.append(run_component(str(notif_server), "Notification Server"))
    
    print("Waiting for Notification Server to start...")
    if wait_for_server('localhost', 5001):
        print("[OK] Notification Server ready")
    else:
        print("[FAIL] Notification Server failed to start")
    
    time.sleep(1)
    
    # 4. Start edge simulator
    edge_sim = base_path / "edge_client" / "edge_simulator.py"
    processes.append(run_component(str(edge_sim), "Edge Simulator"))
    
    print("\n[SUCCESS] All components started")
    print("Press Ctrl+C to stop all services")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[INFO] Stopping all services...")
        for p in processes:
            p.terminate()
            p.wait()

if __name__ == "__main__":
    main()
