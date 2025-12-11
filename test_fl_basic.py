"""Basic FL system test"""
import sys
import time
import subprocess
from pathlib import Path

def test_fl_server():
    """Test FL server starts"""
    print("Testing FL Server...")
    server_path = Path(__file__).parent / "server" / "fl_server.py"
    
    proc = subprocess.Popen([sys.executable, str(server_path)],
                           stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE)
    
    time.sleep(5)
    
    if proc.poll() is None:
        print("[OK] FL Server running")
        proc.terminate()
        proc.wait()
        return True
    else:
        stdout, stderr = proc.communicate()
        print(f"[FAIL] FL Server crashed")
        print(stderr.decode()[:500])
        return False

def test_notification_server():
    """Test notification server starts"""
    print("\nTesting Notification Server...")
    server_path = Path(__file__).parent / "server" / "notification_server.py"
    
    proc = subprocess.Popen([sys.executable, str(server_path)],
                           stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE)
    
    time.sleep(3)
    
    if proc.poll() is None:
        print("[OK] Notification Server running")
        proc.terminate()
        proc.wait()
        return True
    else:
        stdout, stderr = proc.communicate()
        print(f"[FAIL] Notification Server crashed")
        print(stderr.decode()[:500])
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("BASIC FL SYSTEM TEST")
    print("=" * 60)
    
    test1 = test_fl_server()
    test2 = test_notification_server()
    
    print("\n" + "=" * 60)
    if test1 and test2:
        print("[SUCCESS] Both servers can start")
    else:
        print("[FAIL] Some servers failed to start")
    print("=" * 60)
