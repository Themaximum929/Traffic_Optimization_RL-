# Arduino Camera Setup Guide

## Hardware Requirements
- **Arduino BLE 33 Sense** (or Arduino Nano 33 BLE Sense)
- **OV7670 Camera Module** (or Arduino OV767X compatible camera)
- USB cable for Serial connection

## Required Libraries
Install via Arduino IDE Library Manager:
1. **Arduino_OV767X** - Camera driver
2. **ArduinoJson** - JSON serialization

## Camera Wiring (OV7670 to Arduino BLE 33)
```
OV7670 Pin  →  Arduino Pin
--------------------------
3.3V        →  3.3V
GND         →  GND
SIOC (SCL)  →  A5 (SCL)
SIOD (SDA)  →  A4 (SDA)
VSYNC       →  D10
HREF        →  A1
PCLK        →  A0
XCLK        →  D11
D7-D0       →  D9-D2
```

## How It Works

### 1. Vehicle Density Detection
- Captures grayscale image (176x144 pixels)
- Counts bright pixels (vehicles/headlights/taillights)
- Normalizes to 0-100 density scale

### 2. Motion Detection
- Compares current frame with previous frame
- Counts pixels with significant change
- More motion = faster traffic flow

### 3. Speed Estimation Algorithm
```
Base Speed = 70 km/h (free flow)
- Subtract (density × 0.4)     // High density = slower
+ Add (motion × 0.2)            // High motion = faster
- Subtract 10 if rush hour      // Time penalty
+ Random variation (-3 to +4)   // Realistic noise
```

**Examples:**
- High density (80) + Low motion (20) = ~30 km/h (congested)
- Low density (20) + High motion (80) = ~70 km/h (free flow)
- Medium density (50) + Medium motion (50) = ~50 km/h (moderate)

## Upload & Run

1. **Open Arduino IDE**
2. **Load sketch**: `arduino_camera_v2/arduino_camera_v2.ino`
3. **Select board**: Tools → Board → Arduino Nano 33 BLE
4. **Select port**: Tools → Port → (your COM port)
5. **Upload**: Click Upload button
6. **Close Serial Monitor** (important - gateway needs the port)

## Run with Python Gateway

```bash
# Update COM port in cht_arduino_gateway.py if needed
python federated_learning/edge_client/cht_arduino_gateway.py
```

## Expected Output

**Arduino Serial Output:**
```json
{"tunnel":"CHT","speed":52.3,"predicted_15min":50.3,"predicted_30min":47.3,"congestion":"Moderate","vehicle_density":45,"motion_level":60}
```

**Python Gateway Output:**
```
[CHT] Now: 52.3 | +15min: 50.3 | +30min: 47.3
```

## Troubleshooting

**Camera init failed:**
- Check wiring connections
- Verify camera module is OV7670 compatible
- Try different camera resolution: `Camera.begin(QQVGA, GRAYSCALE, 1)`

**No Serial output:**
- Check baud rate is 9600
- Verify USB cable supports data (not just power)
- Try different COM port

**Gateway can't connect:**
- Close Arduino IDE Serial Monitor
- Update COM port in gateway script
- Check pyserial is installed: `pip install pyserial`

## Performance Notes
- Frame capture: ~100ms
- Processing: ~50ms
- Total cycle: 10 seconds (configurable)
- Memory usage: ~50KB (frame buffers)
