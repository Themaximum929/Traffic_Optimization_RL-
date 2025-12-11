from flask import Flask, jsonify
import tensorflow as tf
import numpy as np
from threading import Lock

app = Flask(__name__)
model = None
alert_queue = []
lock = Lock()

def load_model(model_path):
    global model
    model = tf.keras.models.load_model(model_path, compile=False)

def check_congestion(prediction):
    """Check if prediction indicates congestion"""
    return prediction < 30

@app.route('/alerts', methods=['GET'])
def get_alerts():
    with lock:
        if alert_queue:
            alert = alert_queue.pop(0)
            return jsonify({'alert': alert})
    return jsonify({'alert': None})

@app.route('/predict', methods=['POST'])
def predict():
    # Endpoint for predictions (can be extended)
    return jsonify({'status': 'ok'})

def add_alert(message):
    with lock:
        alert_queue.append(message)

if __name__ == '__main__':
    load_model(r'c:\Users\maxch\MaxProjects\NLP\best_model.h5')
    app.run(host='0.0.0.0', port=5001)
