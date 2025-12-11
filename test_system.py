import os
import sys
from pathlib import Path

def test_model_exists():
    """Test if compressed model exists"""
    model_path = Path(__file__).parent / "models" / "traffic_model.tflite"
    if model_path.exists():
        size_kb = model_path.stat().st_size / 1024
        print(f"[OK] Model exists: {size_kb:.2f} KB")
        if size_kb < 250:
            print(f"[OK] Model fits Arduino constraints (<250 KB)")
        else:
            print(f"[FAIL] Model too large for Arduino")
        return True
    else:
        print("[FAIL] Model not found. Run: python utils/model_converter.py")
        return False

def test_imports():
    """Test if required packages are installed"""
    packages = {
        'tensorflow': 'TensorFlow',
        'numpy': 'NumPy',
        'flask': 'Flask',
        'sklearn': 'scikit-learn'
    }
    
    all_ok = True
    for pkg, name in packages.items():
        try:
            __import__(pkg)
            print(f"[OK] {name} installed")
        except ImportError:
            print(f"[FAIL] {name} not installed. Run: pip install {pkg}")
            all_ok = False
    
    return all_ok

def test_file_structure():
    """Test if all required files exist"""
    base = Path(__file__).parent
    required_files = [
        "server/fl_server.py",
        "server/notification_server.py",
        "edge_client/edge_simulator.py",
        "edge_client/arduino_client.ino",
        "utils/model_converter.py",
        "utils/privacy.py",
        "requirements.txt"
    ]
    
    all_ok = True
    for file in required_files:
        path = base / file
        if path.exists():
            print(f"[OK] {file}")
        else:
            print(f"[FAIL] {file} missing")
            all_ok = False
    
    return all_ok

def main():
    print("=" * 60)
    print("FEDERATED LEARNING SYSTEM - PRE-DEPLOYMENT TEST")
    print("=" * 60)
    
    print("\n1. Testing File Structure...")
    files_ok = test_file_structure()
    
    print("\n2. Testing Dependencies...")
    imports_ok = test_imports()
    
    print("\n3. Testing Model...")
    model_ok = test_model_exists()
    
    print("\n" + "=" * 60)
    if files_ok and imports_ok and model_ok:
        print("[SUCCESS] ALL TESTS PASSED - System ready for deployment")
        print("\nNext steps:")
        print("1. Run: python run_system.py")
        print("2. Deploy Arduino firmware")
        print("3. Build Android app")
    else:
        print("[ERROR] SOME TESTS FAILED - Fix issues before deployment")
    print("=" * 60)

if __name__ == "__main__":
    main()
