"""Quick test to check if FL server HTTP API is responding"""
import requests
import json

SERVER_URL = "http://localhost:8888"

print("Testing FL Server HTTP API...")
print(f"URL: {SERVER_URL}/traffic/status")

try:
    response = requests.get(f"{SERVER_URL}/traffic/status?user_id=test123", timeout=5)
    print(f"\nStatus Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print("\n✓ Server is running!")
        print(f"\nTunnel Data:")
        for tunnel, info in data['tunnels'].items():
            print(f"  {tunnel}: {info['current_speed']:.1f} km/h (30min: {info['predicted_30min']:.1f})")
        print(f"\nRecommendations:")
        print(f"  Best Now: {data['recommended_now']}")
        print(f"  Best 30min: {data['recommended_30min']}")
        print(f"  Personalized: {data['personalized_recommendation']}")
    else:
        print(f"✗ Server returned error: {response.status_code}")
        
except requests.exceptions.ConnectionError:
    print("\n✗ Cannot connect to server!")
    print("\nTo fix:")
    print("1. Start the server: python federated_learning/server/fl_server.py")
    print("2. Wait for 'FL Server listening on 0.0.0.0:9000' message")
    print("3. Run this test again")
except Exception as e:
    print(f"\n✗ Error: {e}")
