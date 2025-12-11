# Federated Edge Intelligence System for Smart City Traffic Optimization

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.10+-orange.svg)](https://www.tensorflow.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Privacy-preserving federated learning system for smart city traffic optimization using heterogeneous edge devices (Arduino BLE 33 Sense + Android + Server).

## 🌟 Key Features

- ✅ **Federated Learning** - FedAvg algorithm with client coordination
- ✅ **Privacy Preservation** - Differential Privacy (ε=1.0, δ=1e-5)
- ✅ **Model Compression** - 97% reduction (536 KB → 21.83 KB)
- ✅ **Hardware-Aware** - Heterogeneous device support
- ✅ **Real-time Monitoring** - Live metrics and performance tracking
- ✅ **Adaptive Scheduling** - Battery and network-aware optimization

## 📊 Performance

| Metric | Value |
|--------|-------|
| Model Size (Edge) | 21.83 KB |
| Inference Time | 69.79 ms |
| Privacy Budget | ε=5.0 (5 rounds) |
| Accuracy (MAE) | 47.05 km/h |
| Compression Ratio | 97% |

## 🏗️ Architecture

```
┌─────────────────────────────────────┐
│     FL Server (Coordinator)         │
│  - FedAvg Aggregation               │
│  - Differential Privacy             │
│  - HTTP API for Mobile              │
└──────────┬──────────────────────────┘
           │
    ┌──────┴──────┐
    │             │
┌───▼────┐   ┌───▼────┐
│ Edge   │   │ Cloud  │
│ Device │   │ Client │
│ 21KB   │   │ 536KB  │
└────────┘   └────────┘
```

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run Complete Demo
```bash
python demo_complete_system.py
```

### 3. Run Full System (3 Terminals)

**Terminal 1 - Server:**
```bash
python server/fl_server.py
```

**Terminal 2 - Edge Client:**
```bash
python edge_client/edge_simulator.py
```

**Terminal 3 - Full Client:**
```bash
python test_full_client.py
```

## 📱 Hardware Deployment

### Arduino 33 BLE Sense

**Option 1: With Camera**
```cpp
// Upload: edge_client/arduino_camera.ino
// Requires: OV7670 camera module
```

**Option 2: Simulation**
```cpp
// Upload: edge_client/arduino_simulation.ino
// No camera required
```

### Android App

1. Open `android_client/` in Android Studio
2. Update `SERVER_URL` in `MainActivity.java`
3. Build APK
4. Install on device

## 📁 Project Structure

```
federated_learning/
├── server/
│   ├── fl_server.py              # FL coordinator with DP
│   └── notification_server.py    # Android notification API
├── edge_client/
│   ├── edge_simulator.py         # Python edge client
│   ├── arduino_camera.ino        # Arduino with camera
│   └── arduino_simulation.ino    # Arduino simulation
├── android_client/
│   ├── MainActivity.java         # Android app
│   ├── activity_main.xml         # UI layout
│   └── AndroidManifest.xml       # App config
├── utils/
│   ├── privacy.py                # Differential privacy
│   ├── metrics.py                # Evaluation metrics
│   ├── device_profiler.py        # Hardware profiling
│   ├── adaptive_scheduler.py     # Adaptive behavior
│   └── traffic_generator.py      # Realistic data generation
├── demo_complete_system.py       # Interactive demo
├── run_evaluation.py             # Comprehensive evaluation
└── requirements.txt              # Python dependencies
```

## 🔬 Evaluation

Run comprehensive evaluation:
```bash
python run_evaluation.py
```

**Output:**
- `logs/evaluation_metrics.json` - Complete metrics
- `logs/device_profile.txt` - Hardware profiling

## 🛡️ Privacy & Security

- **Differential Privacy:** ε=1.0 per round, δ=1e-5
- **Gradient Clipping:** L2 norm ≤ 1.0
- **Secure Aggregation:** Weight masking
- **Threat Model:** Honest-but-curious server

## 📊 Advanced Features

### 1. Hierarchical Federated Learning
Multi-tier aggregation: Edge → Server → Cloud

### 2. Real-time Monitoring
Live performance tracking with JSON metrics export

### 3. Adaptive System Behavior
- Battery-aware participation (skip if <20%)
- Network-adaptive aggregation interval
- Dynamic model selection

## 🧪 Testing

```bash
# Test all requirements
python run_evaluation.py

# Test individual components
python utils/device_profiler.py
python utils/traffic_generator.py
python utils/adaptive_scheduler.py
```

## 📖 Documentation

- [Complete Setup Guide](COMPLETE_SETUP_GUIDE.md)
- [Arduino Deployment](ARDUINO_DEPLOYMENT.md)
- [Submission Checklist](SUBMISSION_CHECKLIST.md)

## 🎯 Requirements Met

- ✅ Federated Learning Framework
- ✅ Privacy Preservation (DP + Secure Aggregation)
- ✅ Hardware-Aware Optimization
- ✅ Model Compression (Quantization)
- ✅ System Architecture (End-to-end)
- ✅ 3 Advanced Features

## 📝 Citation

```bibtex
@misc{federated_traffic_2024,
  title={Federated Edge Intelligence System for Smart City Traffic Optimization},
  author={Your Name},
  year={2024},
  howpublished={\url{https://github.com/yourusername/federated-traffic}}
}
```

## 📄 License

MIT License - See [LICENSE](LICENSE) file

## 🤝 Contributing

Contributions welcome! Please open an issue or submit a pull request.

## 📧 Contact

For questions or issues, please open a GitHub issue.

---

**Note:** This is an academic project demonstrating federated learning concepts. For production deployment, additional security hardening and testing is recommended.
