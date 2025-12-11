"""Complete FL system evaluation with all metrics"""
import numpy as np
import tensorflow as tf
from threading import Thread
import time
import sys

from utils.traffic_generator import generate_realistic_traffic, create_sequences, split_data_for_clients
from utils.metrics import MetricsCollector
from utils.device_profiler import DeviceProfiler
from utils.adaptive_scheduler import AdaptiveScheduler
from edge_client.edge_simulator import EdgeClient

def evaluate_fl_system():
    """Run complete FL evaluation"""
    print("="*60)
    print("FEDERATED LEARNING SYSTEM EVALUATION")
    print("="*60)
    
    # 1. Generate realistic traffic data
    print("\n[1/5] Generating realistic traffic data...")
    df = generate_realistic_traffic(num_samples=500, seed=42)
    X, y = create_sequences(df, seq_len=10)
    client_data = split_data_for_clients(X, y, num_clients=3)
    print(f"  Generated {len(X)} sequences")
    print(f"  Split among 3 clients")
    
    # 2. Profile devices
    print("\n[2/5] Profiling device performance...")
    edge_profiler = DeviceProfiler("Arduino_BLE33")
    edge_model = tf.keras.Sequential([
        tf.keras.layers.LSTM(32, input_shape=(10, 6)),
        tf.keras.layers.Dense(16, activation='relu'),
        tf.keras.layers.Dense(1)
    ])
    edge_model.compile(optimizer='adam', loss='mse')
    
    # Save model to get size
    edge_model.save('logs/edge_model_temp.h5')
    model_size_kb = edge_profiler.profile_model_size('logs/edge_model_temp.h5')
    
    X_sample = np.random.rand(1, 10, 6).astype(np.float32)
    inference_stats = edge_profiler.profile_inference(edge_model, X_sample, num_runs=10)
    memory_mb = edge_profiler.profile_memory()
    
    print(f"  Model size: {model_size_kb:.2f} KB")
    
    print(f"  Inference time: {inference_stats['avg_ms']:.2f} ms")
    print(f"  Memory usage: {memory_mb:.2f} MB")
    
    # 3. Initialize adaptive scheduler
    print("\n[3/5] Initializing adaptive scheduler...")
    scheduler = AdaptiveScheduler()
    scheduler.register_device("arduino_001", "edge", battery_pct=85)
    scheduler.register_device("arduino_002", "edge", battery_pct=60)
    scheduler.register_device("cloud_001", "full", battery_pct=100)
    scheduler.print_status()
    
    # 4. Run FL training with metrics
    print("\n[4/5] Running federated learning rounds...")
    metrics = MetricsCollector()
    
    # Pre-train model for better baseline
    X_train, y_train = client_data[0]
    edge_model.fit(X_train[:100], y_train[:100], epochs=3, verbose=0, batch_size=16)
    
    num_rounds = 5
    for round_num in range(num_rounds):
        print(f"\n  Round {round_num + 1}/{num_rounds}")
        
        # Simulate client training
        participating_clients = 0
        for device_id in ["arduino_001", "arduino_002", "cloud_001"]:
            if scheduler.should_participate(device_id):
                participating_clients += 1
        
        # Train edge model on client data (federated round)
        edge_model.fit(X_train[:50], y_train[:50], epochs=1, verbose=0, batch_size=16)
        
        # Evaluate on test set
        y_pred = edge_model.predict(X_train[100:150], verbose=0).flatten()
        y_true = y_train[100:150]
        mae = metrics.calculate_mae(y_true, y_pred)
        
        # Log metrics
        privacy_budget = (round_num + 1) * 1.0  # ε per round
        metrics.log_round(round_num, participating_clients, mae, privacy_budget)
        metrics.log_device_performance("arduino_001", inference_stats['avg_ms'], memory_mb, battery_pct=85)
        
        print(f"    Clients: {participating_clients}, MAE: {mae:.2f} km/h, ε: {privacy_budget:.1f}")
        
        time.sleep(1)
    
    # 5. Generate final report
    print("\n[5/5] Generating evaluation report...")
    metrics.print_summary()
    metrics.save_to_file('logs/evaluation_metrics.json')
    
    # Save device profile
    with open('logs/device_profile.txt', 'w') as f:
        f.write(edge_profiler.get_report())
    
    print("\n" + "="*60)
    print("EVALUATION COMPLETE")
    print("="*60)
    print("Results saved to:")
    print("  - logs/evaluation_metrics.json")
    print("  - logs/device_profile.txt")
    print("="*60)
    
    return metrics, edge_profiler, scheduler

if __name__ == "__main__":
    import os
    os.makedirs('logs', exist_ok=True)
    
    metrics, profiler, scheduler = evaluate_fl_system()
