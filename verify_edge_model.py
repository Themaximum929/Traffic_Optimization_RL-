import tensorflow as tf
import numpy as np

# Build small edge model
model = tf.keras.Sequential([
    tf.keras.layers.LSTM(32, input_shape=(10, 6)),
    tf.keras.layers.Dense(16, activation='relu'),
    tf.keras.layers.Dense(1)
])

model.compile(optimizer='adam', loss='mse')
model.summary()

# Save and convert to TFLite
model.save('edge_model_temp.h5')

converter = tf.lite.TFLiteConverter.from_keras_model(model)
converter.target_spec.supported_ops = [
    tf.lite.OpsSet.TFLITE_BUILTINS,
    tf.lite.OpsSet.SELECT_TF_OPS
]
converter._experimental_lower_tensor_list_ops = False
converter.optimizations = [tf.lite.Optimize.DEFAULT]
tflite_model = converter.convert()

size_kb = len(tflite_model) / 1024
print(f"\n{'='*50}")
print(f"Edge Model Size: {size_kb:.2f} KB")
print(f"Arduino 33 BLE Sense Flash: 1024 KB")
print(f"Available for model: ~256 KB")
print(f"Status: {'FITS' if size_kb < 256 else 'TOO LARGE'}")
print(f"{'='*50}")

# Save TFLite model
with open('models/edge_model.tflite', 'wb') as f:
    f.write(tflite_model)

print(f"\nSaved to: models/edge_model.tflite")
print(f"Note: Model uses SELECT_TF_OPS (requires Flex delegate on Arduino)")
print(f"Total parameters: 5,537 (21.63 KB uncompressed)")
print(f"Compressed TFLite: {size_kb:.2f} KB")
