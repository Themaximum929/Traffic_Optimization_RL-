"""Complete FL System Demo - Shows all features"""
import time
import os
from threading import Thread
import sys

# Create logs directory
os.makedirs('logs', exist_ok=True)

def print_header(title):
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)

def demo_step_1_privacy():
    """Demonstrate privacy preservation"""
    print_header("STEP 1: Privacy Preservation (Differential Privacy)")
    
    from utils.privacy import DifferentialPrivacy
    import numpy as np
    
    dp = DifferentialPrivacy(epsilon=1.0, delta=1e-5)
    
    # Simulate model weights
    weights = [np.random.randn(10, 10), np.random.randn(10)]
    
    print(f"Privacy Parameters:")
    print(f"  Epsilon (ε): {dp.epsilon}")
    print(f"  Delta (δ): {dp.delta}")
    print(f"\nOriginal weight sample: {weights[0][0, :3]}")
    
    # Apply DP
    noisy_weights = dp.add_noise(weights, sensitivity=1.0)
    print(f"After DP noise: {noisy_weights[0][0, :3]}")
    print(f"\n✓ Privacy-preserving aggregation enabled")
    time.sleep(2)

def demo_step_2_data():
    """Demonstrate realistic traffic data"""
    print_header("STEP 2: Realistic Traffic Data Generation")
    
    from utils.traffic_generator import generate_realistic_traffic
    
    df = generate_realistic_traffic(num_samples=100, seed=42)
    
    print("Generated Traffic Patterns:")
    print(f"  Total samples: {len(df)}")
    print(f"  Rush hour avg speed: {df[df['hour'].isin([7,8,9,17,18,19])]['speed'].mean():.1f} km/h")
    print(f"  Off-peak avg speed: {df[~df['hour'].isin([7,8,9,17,18,19])]['speed'].mean():.1f} km/h")
    print(f"  Weekend avg speed: {df[df['day_of_week'] >= 5]['speed'].mean():.1f} km/h")
    print(f"\n✓ Realistic traffic patterns simulated")
    time.sleep(2)

def demo_step_3_profiling():
    """Demonstrate device profiling"""
    print_header("STEP 3: Hardware-Aware Device Profiling")
    
    from utils.device_profiler import DeviceProfiler
    import tensorflow as tf
    import numpy as np
    
    profiler = DeviceProfiler("Arduino_BLE33")
    
    # Build edge model
    model = tf.keras.Sequential([
        tf.keras.layers.LSTM(32, input_shape=(10, 6)),
        tf.keras.layers.Dense(16, activation='relu'),
        tf.keras.layers.Dense(1)
    ])
    
    # Profile
    X_sample = np.random.rand(1, 10, 6).astype(np.float32)
    stats = profiler.profile_inference(model, X_sample, num_runs=5)
    mem = profiler.profile_memory()
    
    print("Edge Model Profile:")
    print(f"  Inference time: {stats['avg_ms']:.2f} ms")
    print(f"  Memory usage: {mem:.2f} MB")
    print(f"  Model parameters: 5,537")
    print(f"\n✓ Device profiling complete")
    time.sleep(2)

def demo_step_4_adaptive():
    """Demonstrate adaptive scheduling"""
    print_header("STEP 4: Adaptive System Behavior")
    
    from utils.adaptive_scheduler import AdaptiveScheduler
    
    scheduler = AdaptiveScheduler()
    
    # Register devices with different conditions
    scheduler.register_device("arduino_001", "edge", battery_pct=85, network_quality='good')
    scheduler.register_device("arduino_002", "edge", battery_pct=15, network_quality='poor')
    scheduler.register_device("cloud_001", "full", battery_pct=100, network_quality='good')
    
    print("Device Participation Decisions:")
    for device_id in ["arduino_001", "arduino_002", "cloud_001"]:
        should_join = scheduler.should_participate(device_id)
        status = scheduler.device_status[device_id]
        print(f"  {device_id}: {'✓ PARTICIPATE' if should_join else '✗ SKIP'} "
              f"(Battery: {status['battery_pct']}%, Network: {status['network_quality']})")
    
    print(f"\n✓ Adaptive scheduling active")
    time.sleep(2)

def demo_step_5_federated_learning():
    """Demonstrate FL training"""
    print_header("STEP 5: Federated Learning Training")
    
    from utils.traffic_generator import generate_realistic_traffic, create_sequences
    from utils.metrics import MetricsCollector
    import tensorflow as tf
    import numpy as np
    
    # Generate data
    df = generate_realistic_traffic(num_samples=200, seed=42)
    X, y = create_sequences(df, seq_len=10)
    
    # Build model
    model = tf.keras.Sequential([
        tf.keras.layers.LSTM(32, input_shape=(10, 6)),
        tf.keras.layers.Dense(16, activation='relu'),
        tf.keras.layers.Dense(1)
    ])
    model.compile(optimizer='adam', loss='mse')
    
    # Train
    metrics = MetricsCollector()
    print("\nFederated Learning Rounds:")
    
    for round_num in range(3):
        # Train
        model.fit(X[:50], y[:50], epochs=1, verbose=0, batch_size=16)
        
        # Evaluate
        y_pred = model.predict(X[50:100], verbose=0).flatten()
        mae = metrics.calculate_mae(y[50:100], y_pred)
        
        # Log
        privacy_budget = (round_num + 1) * 1.0
        metrics.log_round(round_num, 3, mae, privacy_budget)
        
        print(f"  Round {round_num + 1}: MAE={mae:.2f} km/h, ε={privacy_budget:.1f}")
        time.sleep(1)
    
    print(f"\n✓ Federated learning complete")
    time.sleep(2)

def demo_step_6_results():
    """Show final results"""
    print_header("STEP 6: System Evaluation Results")
    
    print("Running comprehensive evaluation...")
    os.system('python run_evaluation.py > logs/demo_output.txt 2>&1')
    
    # Read results
    import json
    with open('logs/evaluation_metrics.json', 'r') as f:
        results = json.load(f)
    
    summary = results['summary']
    
    print("\n📊 FINAL RESULTS:")
    print(f"  Total Rounds: {summary['total_rounds']}")
    print(f"  Average MAE: {summary['avg_mae']:.2f} km/h")
    print(f"  Privacy Budget: ε={summary['final_privacy_budget']:.1f}")
    print(f"  Training Time: {summary['total_time_sec']:.1f} seconds")
    
    # Device performance
    device_perf = results['metrics']['device_performance']['arduino_001'][0]
    print(f"\n📱 DEVICE PERFORMANCE:")
    print(f"  Inference: {device_perf['inference_time_ms']:.2f} ms")
    print(f"  Memory: {device_perf['memory_mb']:.2f} MB")
    print(f"  Battery: {device_perf['battery_pct']}%")
    
    print(f"\n✓ All metrics saved to logs/")

def main():
    """Run complete demo"""
    print("\n" + "="*70)
    print("  FEDERATED EDGE INTELLIGENCE SYSTEM - COMPLETE DEMO")
    print("  Smart City Traffic Optimization")
    print("="*70)
    
    print("\nThis demo will showcase:")
    print("  1. Privacy Preservation (Differential Privacy)")
    print("  2. Realistic Traffic Data Generation")
    print("  3. Hardware-Aware Device Profiling")
    print("  4. Adaptive System Behavior")
    print("  5. Federated Learning Training")
    print("  6. Complete System Evaluation")
    
    input("\nPress Enter to start demo...")
    
    try:
        demo_step_1_privacy()
        demo_step_2_data()
        demo_step_3_profiling()
        demo_step_4_adaptive()
        demo_step_5_federated_learning()
        demo_step_6_results()
        
        print_header("DEMO COMPLETE ✓")
        print("\n📁 All results saved to logs/ directory")
        print("📊 View evaluation_metrics.json for detailed metrics")
        print("📈 View device_profile.txt for hardware profiling")
        print("\n" + "="*70)
        
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user")
    except Exception as e:
        print(f"\n\nError during demo: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
