"""Generate realistic traffic data for testing FL system"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

def generate_realistic_traffic(num_samples=1000, seed=42):
    """Generate realistic traffic patterns simulating real-world scenarios"""
    np.random.seed(seed)
    
    data = []
    start_time = datetime(2024, 1, 1, 0, 0)
    
    for i in range(num_samples):
        timestamp = start_time + timedelta(minutes=i*5)
        hour = timestamp.hour
        day_of_week = timestamp.weekday()
        
        # Rush hour patterns (7-9 AM, 5-7 PM)
        is_rush_hour = (7 <= hour <= 9) or (17 <= hour <= 19)
        is_weekend = day_of_week >= 5
        
        # Base speed (km/h)
        if is_weekend:
            base_speed = 65 + np.random.normal(0, 5)
        elif is_rush_hour:
            base_speed = 35 + np.random.normal(0, 8)
        else:
            base_speed = 55 + np.random.normal(0, 7)
        
        # Volume (vehicles/hour)
        if is_rush_hour and not is_weekend:
            volume = 800 + np.random.normal(0, 100)
        elif is_weekend:
            volume = 400 + np.random.normal(0, 80)
        else:
            volume = 500 + np.random.normal(0, 90)
        
        # Occupancy (%)
        occupancy = min(100, max(0, (volume / 1000) * 100 + np.random.normal(0, 5)))
        
        # Weather impact (0=clear, 1=rain, 2=heavy rain)
        weather = np.random.choice([0, 1, 2], p=[0.7, 0.25, 0.05])
        speed = base_speed * (1 - weather * 0.15)
        
        data.append({
            'speed': speed,
            'volume': volume,
            'occupancy': occupancy,
            'hour': hour,
            'day_of_week': day_of_week,
            'weather': weather
        })
    
    return pd.DataFrame(data)

def create_sequences(df, seq_len=10):
    """Create time-series sequences for LSTM"""
    features = ['speed', 'volume', 'occupancy', 'hour', 'day_of_week', 'weather']
    X = df[features].values
    
    X_seq, y_seq = [], []
    for i in range(len(X) - seq_len):
        X_seq.append(X[i:i+seq_len])
        y_seq.append(X[i+seq_len, 0])  # Predict next speed
    
    return np.array(X_seq), np.array(y_seq)

def split_data_for_clients(X, y, num_clients=5):
    """Split data among clients (simulating distributed data)"""
    samples_per_client = len(X) // num_clients
    client_data = []
    
    for i in range(num_clients):
        start = i * samples_per_client
        end = start + samples_per_client
        client_data.append((X[start:end], y[start:end]))
    
    return client_data

if __name__ == "__main__":
    # Test data generation
    df = generate_realistic_traffic(1000)
    print("Generated traffic data:")
    print(df.describe())
    print(f"\nRush hour avg speed: {df[df['hour'].isin([7,8,9,17,18,19])]['speed'].mean():.1f} km/h")
    print(f"Off-peak avg speed: {df[~df['hour'].isin([7,8,9,17,18,19])]['speed'].mean():.1f} km/h")
