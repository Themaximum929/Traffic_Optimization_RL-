"""Evaluation metrics for FL system"""
import numpy as np
import json
import time
from datetime import datetime

class MetricsCollector:
    def __init__(self):
        self.metrics = {
            'rounds': [],
            'accuracy': [],
            'communication': [],
            'privacy': [],
            'device_performance': {}
        }
        self.start_time = time.time()
    
    def log_round(self, round_num, num_clients, mae, privacy_budget):
        """Log metrics for each FL round"""
        self.metrics['rounds'].append({
            'round': round_num,
            'timestamp': datetime.now().isoformat(),
            'num_clients': num_clients,
            'mae': mae,
            'privacy_budget': privacy_budget
        })
    
    def log_communication(self, device_id, bytes_sent, bytes_received, latency_ms):
        """Log communication overhead"""
        self.metrics['communication'].append({
            'device_id': device_id,
            'bytes_sent': bytes_sent,
            'bytes_received': bytes_received,
            'latency_ms': latency_ms,
            'timestamp': datetime.now().isoformat()
        })
    
    def log_device_performance(self, device_id, inference_time_ms, memory_mb, battery_pct=None):
        """Log device-specific performance"""
        if device_id not in self.metrics['device_performance']:
            self.metrics['device_performance'][device_id] = []
        
        self.metrics['device_performance'][device_id].append({
            'inference_time_ms': inference_time_ms,
            'memory_mb': memory_mb,
            'battery_pct': battery_pct,
            'timestamp': datetime.now().isoformat()
        })
    
    def calculate_mae(self, y_true, y_pred):
        """Calculate Mean Absolute Error"""
        return np.mean(np.abs(y_true - y_pred))
    
    def calculate_rmse(self, y_true, y_pred):
        """Calculate Root Mean Squared Error"""
        return np.sqrt(np.mean((y_true - y_pred) ** 2))
    
    def get_summary(self):
        """Get summary statistics"""
        if not self.metrics['rounds']:
            return "No metrics collected yet"
        
        avg_mae = np.mean([r['mae'] for r in self.metrics['rounds']])
        total_rounds = len(self.metrics['rounds'])
        total_time = time.time() - self.start_time
        
        summary = {
            'total_rounds': total_rounds,
            'avg_mae': avg_mae,
            'total_time_sec': total_time,
            'avg_time_per_round': total_time / total_rounds if total_rounds > 0 else 0,
            'final_privacy_budget': self.metrics['rounds'][-1]['privacy_budget'] if self.metrics['rounds'] else 0
        }
        
        return summary
    
    def save_to_file(self, filepath):
        """Save metrics to JSON file"""
        with open(filepath, 'w') as f:
            json.dump({
                'metrics': self.metrics,
                'summary': self.get_summary()
            }, f, indent=2)
        print(f"Metrics saved to {filepath}")
    
    def print_summary(self):
        """Print summary to console"""
        summary = self.get_summary()
        print("\n" + "="*50)
        print("FEDERATED LEARNING EVALUATION SUMMARY")
        print("="*50)
        print(f"Total Rounds: {summary['total_rounds']}")
        print(f"Average MAE: {summary['avg_mae']:.2f} km/h")
        print(f"Total Time: {summary['total_time_sec']:.1f} seconds")
        print(f"Avg Time/Round: {summary['avg_time_per_round']:.1f} seconds")
        print(f"Privacy Budget (ε): {summary['final_privacy_budget']:.2f}")
        print("="*50)
