"""Run edge client with real traffic data"""
import pandas as pd
import numpy as np
from edge_client.edge_simulator import EdgeClient

# Load your real traffic dataset
df = pd.read_csv(r'c:\Users\maxch\MaxProjects\NLP\traffic_data.csv')

# Prepare data (adjust column names to match your dataset)
features = ['speed', 'volume', 'occupancy', 'hour', 'day_of_week', 'weather']
X = df[features].values

# Reshape to (samples, timesteps=10, features=6)
n_samples = len(X) // 10
X_train = X[:n_samples*10].reshape(n_samples, 10, 6)
y_train = df['speed'].values[:n_samples]

print(f"Training with {n_samples} real traffic samples")

# Run edge client with real data
client = EdgeClient("arduino_001", use_small_model=True)
client.run(X_train, y_train, rounds=5)
