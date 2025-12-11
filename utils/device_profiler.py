"""Device profiling for hardware-aware optimization"""
import time
import psutil
import numpy as np
import tensorflow as tf

class DeviceProfiler:
    def __init__(self, device_name):
        self.device_name = device_name
        self.profile = {
            'device_name': device_name,
            'inference_times': [],
            'memory_usage': [],
            'model_size_kb': 0
        }
    
    def profile_inference(self, model, X_sample, num_runs=10):
        """Profile model inference time"""
        times = []
        for _ in range(num_runs):
            start = time.time()
            _ = model.predict(X_sample, verbose=0)
            times.append((time.time() - start) * 1000)  # Convert to ms
        
        self.profile['inference_times'] = times
        return {
            'avg_ms': np.mean(times),
            'min_ms': np.min(times),
            'max_ms': np.max(times),
            'std_ms': np.std(times)
        }
    
    def profile_memory(self):
        """Profile memory usage"""
        process = psutil.Process()
        mem_info = process.memory_info()
        mem_mb = mem_info.rss / 1024 / 1024
        self.profile['memory_usage'].append(mem_mb)
        return mem_mb
    
    def profile_model_size(self, model_path):
        """Get model size"""
        import os
        size_bytes = os.path.getsize(model_path)
        size_kb = size_bytes / 1024
        self.profile['model_size_kb'] = size_kb
        return size_kb
    
    def estimate_arduino_performance(self, model):
        """Estimate Arduino 33 BLE performance"""
        # Arduino specs
        arduino_mhz = 64
        pc_mhz = 3000  # Approximate PC speed
        speed_ratio = pc_mhz / arduino_mhz
        
        # Profile on PC
        X_sample = np.random.rand(1, 10, 6).astype(np.float32)
        pc_time = self.profile_inference(model, X_sample, num_runs=5)
        
        # Estimate Arduino time
        arduino_estimate = {
            'estimated_inference_ms': pc_time['avg_ms'] * speed_ratio,
            'pc_inference_ms': pc_time['avg_ms'],
            'speed_ratio': speed_ratio,
            'fits_arduino': self.profile['model_size_kb'] < 256
        }
        
        return arduino_estimate
    
    def get_report(self):
        """Generate profiling report"""
        report = f"""
{'='*60}
DEVICE PROFILING REPORT: {self.device_name}
{'='*60}
Model Size: {self.profile['model_size_kb']:.2f} KB

Inference Performance:
  Average: {np.mean(self.profile['inference_times']):.2f} ms
  Min: {np.min(self.profile['inference_times']):.2f} ms
  Max: {np.max(self.profile['inference_times']):.2f} ms
  Std Dev: {np.std(self.profile['inference_times']):.2f} ms

Memory Usage:
  Current: {self.profile['memory_usage'][-1]:.2f} MB
  Average: {np.mean(self.profile['memory_usage']):.2f} MB

{'='*60}
"""
        return report

def profile_all_devices():
    """Profile both edge and full models"""
    print("Profiling Edge Model (Arduino)...")
    edge_profiler = DeviceProfiler("Arduino_BLE33")
    
    # Build edge model
    edge_model = tf.keras.Sequential([
        tf.keras.layers.LSTM(32, input_shape=(10, 6)),
        tf.keras.layers.Dense(16, activation='relu'),
        tf.keras.layers.Dense(1)
    ])
    
    X_sample = np.random.rand(1, 10, 6).astype(np.float32)
    edge_stats = edge_profiler.profile_inference(edge_model, X_sample)
    edge_mem = edge_profiler.profile_memory()
    arduino_est = edge_profiler.estimate_arduino_performance(edge_model)
    
    print(f"\nEdge Model Performance:")
    print(f"  PC Inference: {edge_stats['avg_ms']:.2f} ms")
    print(f"  Arduino Estimate: {arduino_est['estimated_inference_ms']:.2f} ms")
    print(f"  Memory: {edge_mem:.2f} MB")
    print(f"  Fits Arduino: {arduino_est['fits_arduino']}")
    
    return {
        'edge': edge_profiler.profile,
        'arduino_estimate': arduino_est
    }

if __name__ == "__main__":
    profile_all_devices()
