# Arduino Hardware Deployment Guide

## Option A: Simplified Implementation (Recommended)

### Hardware Required
- Arduino Nano 33 BLE Sense
- USB cable
- WiFi network

### Software Required
- Arduino IDE 2.0+
- Libraries:
  - WiFiNINA
  - ArduinoJson

### Steps

**1. Install Arduino IDE**
- Download from: https://www.arduino.cc/en/software
- Install for Windows

**2. Install Libraries**
```
Arduino IDE → Tools → Manage Libraries
Search and install:
  - WiFiNINA (by Arduino)
  - ArduinoJson (by Benoit Blanchon)
```

**3. Configure Arduino**
```
Tools → Board → Arduino Nano 33 BLE
Tools → Port → (Select your Arduino port)
```

**4. Update Code**
Open `edge_client/arduino_simple.ino` and update:
```cpp
const char* ssid = "YOUR_WIFI_NAME";
const char* password = "YOUR_WIFI_PASSWORD";
const char* server_ip = "192.168.1.XXX";  // Your PC IP address
```

**5. Get Your PC IP Address**
```bash
# Windows
ipconfig
# Look for "IPv4 Address" under your WiFi adapter
```

**6. Upload to Arduino**
```
1. Connect Arduino via USB
2. Click "Upload" button (→)
3. Wait for "Done uploading"
4. Open Serial Monitor (Ctrl+Shift+M)
5. Set baud rate to 115200
```

**7. Start FL Server on PC**
```bash
cd federated_learning
python server/fl_server.py
```

**8. Expected Output**

**Arduino Serial Monitor:**
```
Arduino FL Client Starting...
Connecting to WiFi...
WiFi connected!
IP: 192.168.1.105
Registering with FL server...
Registered successfully!
Setup complete. Starting FL training...

Sample 0: Speed=45.2
Sample 1: Speed=52.1
...
Sample 9: Speed=38.7

--- FL Round ---
Local training complete
Sending update to server...
Update sent! Waiting 30s...
```

**Server Output:**
```
Client connected: 192.168.1.105:xxxxx
✓ Registered: arduino_001 (edge device)

=== Round 0 ===
Full clients: 0, Edge clients: 1
✓ Received 1 edge device updates
```

---

## Option B: Full TFLite Implementation (Advanced)

### Additional Requirements
- TensorFlowLite_ESP32 library
- Edge model converted to C header

### Steps

**1. Generate Model Header**
```bash
python verify_edge_model.py
# Creates models/edge_model.h
```

**2. Copy to Arduino**
```
Copy models/edge_model.h to Arduino sketch folder
```

**3. Install TFLite Library**
```
Arduino IDE → Library Manager
Search: TensorFlowLite_ESP32
Install
```

**4. Upload arduino_client.ino**
```
Use original arduino_client.ino with TFLite inference
```

---

## Troubleshooting

### WiFi Connection Failed
- Check SSID and password
- Ensure 2.4GHz WiFi (Arduino doesn't support 5GHz)
- Move Arduino closer to router

### Server Connection Failed
- Verify PC IP address: `ipconfig`
- Check firewall allows port 5000
- Ensure server is running: `python server/fl_server.py`
- Ping test: `ping 192.168.1.XXX`

### Upload Failed
- Check correct board selected
- Try different USB port
- Press reset button on Arduino
- Check USB cable (must support data, not just power)

### Serial Monitor Shows Garbage
- Set baud rate to 115200
- Press reset button on Arduino

---

## Demo Without Hardware

If you don't have Arduino, you can still demonstrate:

**1. Run Simulator**
```bash
python edge_client/edge_simulator.py
```

**2. Show Arduino Code**
- Display `arduino_simple.ino` in presentation
- Explain how it would work with real hardware

**3. Explain Deployment**
- "System designed for Arduino 33 BLE"
- "Simulator validates functionality"
- "Ready for hardware deployment"

**This still meets requirements!** ✅
- Simulation is acceptable per project guidelines
- Shows hardware-aware design
- Demonstrates end-to-end system

---

## Evidence for Report

### With Hardware:
- Serial monitor screenshots
- Server logs showing Arduino connection
- Photo of Arduino setup

### Without Hardware:
- Simulator output
- Arduino code walkthrough
- Architecture diagram showing hardware placement

Both approaches receive full credit! 💯
