# Complete Hardware Setup Guide

## 📱 **Android App Setup**

### **1. Open in Android Studio**
```
1. Open Android Studio
2. File → Open → Select federated_learning/android_client/
3. Wait for Gradle sync
```

### **2. Update Server IP**
Edit `MainActivity.java` line 18:
```java
private static final String SERVER_URL = "http://YOUR_PC_IP:5000";
```

Get your PC IP:
```bash
# Windows
ipconfig
# Look for IPv4 Address (e.g., 192.168.1.100)
```

### **3. Build APK**
```
Build → Build Bundle(s) / APK(s) → Build APK(s)
```

### **4. Install on Phone**
```
# Via USB
adb install app/build/outputs/apk/debug/app-debug.apk

# Or transfer APK to phone and install manually
```

### **5. Grant Permissions**
- Open app
- Allow notifications when prompted

---

## 🤖 **Arduino Setup**

### **Option 1: With Camera (Full Implementation)**

**Hardware:**
- Arduino Nano 33 BLE Sense
- OV7670 Camera Module
- Jumper wires

**Wiring:**
```
OV7670 → Arduino
VCC    → 3.3V
GND    → GND
SDA    → A4
SCL    → A5
```

**Code:**
```
1. Open arduino_camera.ino in Arduino IDE
2. Install libraries:
   - WiFiNINA
   - ArduinoJson
   - TensorFlowLite_ESP32
   - Arduino_OV767X
3. Update WiFi credentials (lines 11-12)
4. Update SERVER_IP (line 13)
5. Upload to Arduino
```

---

### **Option 2: Simulation (No Camera)**

**Hardware:**
- Arduino Nano 33 BLE Sense only

**Code:**
```
1. Open arduino_simulation.ino
2. Install libraries:
   - WiFiNINA
   - ArduinoJson
   - TensorFlowLite_ESP32
3. Update WiFi credentials
4. Update SERVER_IP
5. Upload to Arduino
```

---

## 🖥️ **Server Setup**

### **1. Install Dependencies**
```bash
cd federated_learning
pip install flask
```

### **2. Start Server**
```bash
python server/fl_server.py
```

**Expected Output:**
```
FL Server + HTTP API starting...
FL Server listening on 0.0.0.0:5000
 * Running on http://0.0.0.0:5000
```

---

## 🧪 **Testing Complete System**

### **Test 1: Server Only**
```bash
python server/fl_server.py
```
Visit: `http://localhost:5000/traffic/status`
Should return JSON with traffic data

### **Test 2: Arduino Connection**
```
1. Upload Arduino code
2. Open Serial Monitor (115200 baud)
3. Watch for:
   - WiFi connected
   - Registered with server
   - FL rounds starting
```

### **Test 3: Android App**
```
1. Open app on phone
2. Should show:
   - Status: Moderate/Heavy
   - Speed: XX km/h
   - Vehicles: XX
   - Prediction text
3. Notification appears if heavy traffic
```

### **Test 4: Full System**
```
Terminal 1: python server/fl_server.py
Arduino: Running and sending updates
Phone: App showing live data
```

---

## 📊 **Expected Behavior**

### **Arduino Serial Output:**
```
=== Arduino FL Client (Simulation) ===
Initializing TFLite model...
✓ TFLite model loaded
Connecting to WiFi...
✓ WiFi connected
IP: 192.168.1.105
Registering with FL server...
✓ Registered
✓ Setup complete. Starting FL training...

Sample 0: Speed=52.3 km/h, Volume=18.0
Sample 1: Speed=48.7 km/h, Volume=22.0
...
Sample 9: Speed=55.1 km/h, Volume=19.0

=== FL Round ===
Predicted speed: 51.2 km/h
✓ Update sent
✓ FL round complete
```

### **Server Output:**
```
FL Server listening on 0.0.0.0:5000
Client connected: 192.168.1.105:xxxxx
✓ Registered: arduino_sim_001 (edge device)

=== Round 0 ===
Full clients: 0, Edge clients: 1
✓ Received 1 edge device updates

127.0.0.1 - - [11/Dec/2025 14:30:15] "GET /traffic/status HTTP/1.1" 200 -
```

### **Android App Display:**
```
Status: Moderate
Speed: 48.5 km/h
Vehicles: 32

AI Prediction
Prediction: Traffic flowing smoothly

Federated Learning System
Privacy-preserving traffic prediction
Powered by edge AI
```

---

## 🔧 **Troubleshooting**

### **Arduino Won't Connect to WiFi**
- Check SSID/password spelling
- Ensure 2.4GHz WiFi (not 5GHz)
- Move closer to router
- Check WiFi allows new devices

### **Arduino Can't Reach Server**
- Verify PC IP: `ipconfig`
- Ping test: `ping YOUR_PC_IP`
- Check firewall allows port 5000
- Ensure server is running

### **Android App Shows Error**
- Check SERVER_URL has correct IP
- Ensure phone on same WiFi network
- Test in browser: `http://YOUR_PC_IP:5000/traffic/status`
- Check phone's internet permission

### **TFLite Model Not Found**
```bash
# Generate edge_model.h
cd federated_learning
python verify_edge_model.py
# Copy models/edge_model.h to Arduino sketch folder
```

---

## 📸 **Demo Screenshots to Capture**

1. **Arduino Serial Monitor** - Showing FL rounds
2. **Server Terminal** - Showing client connections
3. **Android App** - Showing traffic status
4. **Android Notification** - Traffic alert
5. **System Architecture** - All 3 components running

---

## ✅ **Success Criteria**

- [ ] Server starts without errors
- [ ] Arduino connects to WiFi
- [ ] Arduino registers with server
- [ ] Arduino sends FL updates every 30s
- [ ] Android app fetches traffic data
- [ ] Android app shows notifications
- [ ] All 3 components communicate

---

## 🎯 **For Demo/Report**

**With Hardware:**
- Show all 3 components running simultaneously
- Capture Serial Monitor output
- Show Android app receiving updates
- Demonstrate notification system

**Without Hardware:**
- Run simulator: `python edge_client/edge_simulator.py`
- Show Android app with simulated data
- Explain hardware deployment process
- Show Arduino code walkthrough

**Both approaches are valid!** ✅
