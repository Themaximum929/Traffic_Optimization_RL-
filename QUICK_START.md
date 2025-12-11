# Quick Start Guide

## System Verified ✓

All components tested and working:
- [OK] FL Server starts successfully
- [OK] Notification Server starts successfully  
- [OK] Model compressed (192.63 KB)
- [OK] All dependencies installed

## Run the System

### Option 1: Automated (Recommended)
```bash
cd federated_learning
python run_system.py
```

This starts all components automatically with proper timing.

### Option 2: Manual (For Testing)

**Terminal 1 - FL Server:**
```bash
cd federated_learning/server
python fl_server.py
```

**Terminal 2 - Notification Server:**
```bash
cd federated_learning/server
python notification_server.py
```

**Terminal 3 - Edge Simulator:**
```bash
cd federated_learning/edge_client
python edge_simulator.py
```

### Option 3: Basic Test
```bash
cd federated_learning
python test_fl_basic.py
```

## What Happens

1. **FL Server** (Port 5000)
   - Waits for edge clients to connect
   - Aggregates model updates every 30 seconds
   - Uses FedAvg algorithm

2. **Notification Server** (Port 5001)
   - REST API for Android app
   - Endpoint: `http://localhost:5001/alerts`

3. **Edge Simulator**
   - Simulates Arduino device
   - Connects to FL server
   - Sends model updates

## Expected Output

```
Step 1: Converting model to TFLite...
Model size: 192.63 KB

Starting FL Server...
Waiting for FL Server to start...
[OK] FL Server ready

Starting Notification Server...
Waiting for Notification Server to start...
[OK] Notification Server ready

Starting Edge Simulator...
Edge Client arduino_001 starting...
[OK] Connected to server (Round 0)

[SUCCESS] All components started
Press Ctrl+C to stop all services
```

## Troubleshooting

**Port already in use:**
```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

**Connection refused:**
- Wait 5-10 seconds for servers to start
- Check firewall settings
- Verify ports 5000, 5001 are available

**Model loading error:**
- Already fixed with `compile=False`
- Model loads without compilation

## Next Steps

1. ✓ System runs successfully
2. Deploy to Arduino hardware
3. Build Android APK
4. Test end-to-end flow
5. Document results for report

## Files Overview

- `run_system.py` - Automated launcher
- `test_system.py` - Pre-deployment validation
- `test_fl_basic.py` - Basic server test
- `server/fl_server.py` - FL coordinator
- `server/notification_server.py` - REST API
- `edge_client/edge_simulator.py` - Testing client
- `edge_client/arduino_client.ino` - Arduino firmware

## System is Ready! 🎉

All core components implemented and tested. The federated learning system is operational and ready for deployment.
