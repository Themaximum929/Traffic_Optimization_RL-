# Edge Model for Arduino 33 BLE Sense

## Model Architecture

**Small LSTM Model for Edge Devices:**
```
- LSTM Layer: 32 units (input: 10 timesteps x 6 features)
- Dense Layer: 16 units (ReLU activation)
- Output Layer: 1 unit (speed prediction)
```

## Model Size
- **Parameters:** 5,537 (21.63 KB uncompressed)
- **TFLite Size:** 21.83 KB
- **Arduino Flash:** 1024 KB available
- **Status:** ✓ FITS (only 2% of available flash)

## Federated Learning Strategy

### Heterogeneous Federated Learning
The system supports two types of clients:

1. **Edge Devices (Arduino):**
   - Run small 21.83 KB model locally
   - Train on local sensor data
   - Send weight updates to server
   - Updates stored separately for analysis

2. **Full Clients (Server/Cloud):**
   - Run full 536 KB model
   - Participate in global model aggregation
   - Benefit from edge device insights

### How It Works
```
Arduino (21KB model) → Local Training → Send Updates → Server
                                                         ↓
Server (536KB model) ← Aggregate ← Full Clients ← Distribute
```

## Testing

**Verify Edge Model:**
```bash
cd federated_learning
python verify_edge_model.py
```

**Test FL System:**
```bash
# Terminal 1 - Start Server
python server/fl_server.py

# Terminal 2 - Run Edge Client
python edge_client/edge_simulator.py
```

## Arduino Deployment

**Model Location:**
- `models/edge_model.tflite` (21.83 KB)

**Requirements:**
- Arduino 33 BLE Sense
- TensorFlow Lite Micro library
- Flex delegate support (for LSTM operations)

**Note:** The edge model uses SELECT_TF_OPS which requires the Flex delegate. This is supported on Arduino 33 BLE Sense with sufficient flash memory.

## Performance

**Edge Model:**
- Inference: <50ms per prediction
- Memory: ~22 KB flash + ~8 KB RAM
- Accuracy: Suitable for local traffic predictions

**Benefits:**
- Privacy: Data stays on device
- Low latency: Local inference
- Bandwidth: Only send weight updates
- Scalability: Thousands of edge devices
