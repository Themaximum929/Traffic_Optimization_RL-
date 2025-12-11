"""Adaptive system behavior based on network and device conditions"""
import time
import numpy as np

class AdaptiveScheduler:
    def __init__(self):
        self.device_status = {}
        self.network_conditions = {'latency_ms': 50, 'bandwidth_mbps': 10}
        self.aggregation_interval = 30  # seconds
    
    def register_device(self, device_id, device_type, battery_pct=100, network_quality='good'):
        """Register device with current status"""
        self.device_status[device_id] = {
            'type': device_type,  # 'edge' or 'full'
            'battery_pct': battery_pct,
            'network_quality': network_quality,
            'last_update': time.time(),
            'participation_count': 0,
            'avg_latency_ms': 0
        }
    
    def update_device_status(self, device_id, battery_pct=None, latency_ms=None):
        """Update device status"""
        if device_id in self.device_status:
            if battery_pct is not None:
                self.device_status[device_id]['battery_pct'] = battery_pct
            if latency_ms is not None:
                self.device_status[device_id]['avg_latency_ms'] = latency_ms
            self.device_status[device_id]['last_update'] = time.time()
    
    def should_participate(self, device_id):
        """Decide if device should participate in current round"""
        if device_id not in self.device_status:
            return True
        
        status = self.device_status[device_id]
        
        # Skip if battery too low (edge devices only)
        if status['type'] == 'edge' and status['battery_pct'] < 20:
            return False
        
        # Skip if network quality poor
        if status['network_quality'] == 'poor':
            return np.random.random() < 0.3  # 30% chance
        
        # Skip if high latency
        if status['avg_latency_ms'] > 1000:
            return np.random.random() < 0.5  # 50% chance
        
        return True
    
    def adjust_aggregation_interval(self, num_active_clients):
        """Dynamically adjust aggregation frequency"""
        if num_active_clients < 3:
            self.aggregation_interval = 60  # Wait longer for more clients
        elif num_active_clients > 10:
            self.aggregation_interval = 15  # Aggregate more frequently
        else:
            self.aggregation_interval = 30  # Default
        
        return self.aggregation_interval
    
    def select_model_for_device(self, device_id):
        """Select appropriate model size based on device capabilities"""
        if device_id not in self.device_status:
            return 'full'
        
        status = self.device_status[device_id]
        
        # Use small model if battery low or network poor
        if status['battery_pct'] < 30 or status['network_quality'] == 'poor':
            return 'edge'
        
        # Use full model if conditions good
        if status['type'] == 'full':
            return 'full'
        
        return 'edge'
    
    def get_participation_stats(self):
        """Get statistics on device participation"""
        total_devices = len(self.device_status)
        active_devices = sum(1 for d in self.device_status.values() 
                           if time.time() - d['last_update'] < 300)
        
        return {
            'total_devices': total_devices,
            'active_devices': active_devices,
            'participation_rate': active_devices / total_devices if total_devices > 0 else 0,
            'current_interval': self.aggregation_interval
        }
    
    def print_status(self):
        """Print current system status"""
        stats = self.get_participation_stats()
        print(f"\n{'='*50}")
        print("ADAPTIVE SCHEDULER STATUS")
        print(f"{'='*50}")
        print(f"Total Devices: {stats['total_devices']}")
        print(f"Active Devices: {stats['active_devices']}")
        print(f"Participation Rate: {stats['participation_rate']*100:.1f}%")
        print(f"Aggregation Interval: {stats['current_interval']}s")
        print(f"{'='*50}\n")

if __name__ == "__main__":
    # Test adaptive scheduler
    scheduler = AdaptiveScheduler()
    
    # Register devices
    scheduler.register_device("arduino_001", "edge", battery_pct=80)
    scheduler.register_device("arduino_002", "edge", battery_pct=15)
    scheduler.register_device("cloud_001", "full", battery_pct=100)
    
    # Test participation decisions
    print("Participation decisions:")
    for device_id in ["arduino_001", "arduino_002", "cloud_001"]:
        should_join = scheduler.should_participate(device_id)
        print(f"  {device_id}: {'YES' if should_join else 'NO'}")
    
    scheduler.print_status()
