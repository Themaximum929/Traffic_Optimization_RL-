import tensorflow as tf
import numpy as np

def convert_to_tflite(model_path, output_path, quantize=True):
    """Convert Keras model to TensorFlow Lite for Arduino"""
    model = tf.keras.models.load_model(model_path, compile=False)
    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    
    converter.target_spec.supported_ops = [
        tf.lite.OpsSet.TFLITE_BUILTINS,
        tf.lite.OpsSet.SELECT_TF_OPS
    ]
    converter._experimental_lower_tensor_list_ops = False
    
    if quantize:
        converter.optimizations = [tf.lite.Optimize.DEFAULT]
    
    tflite_model = converter.convert()
    
    with open(output_path, 'wb') as f:
        f.write(tflite_model)
    
    size_kb = len(tflite_model) / 1024
    print(f"Model size: {size_kb:.2f} KB")
    return size_kb

def convert_to_header(tflite_path, header_path):
    """Convert TFLite model to C header for Arduino"""
    with open(tflite_path, 'rb') as f:
        model_data = f.read()
    
    hex_array = ', '.join([f'0x{b:02x}' for b in model_data])
    
    header = f"""#ifndef MODEL_H
#define MODEL_H

const unsigned char model_data[] = {{{hex_array}}};
const unsigned int model_data_len = {len(model_data)};

#endif
"""
    
    with open(header_path, 'w') as f:
        f.write(header)
    
    print(f"Header file created: {header_path}")

if __name__ == "__main__":
    model_path = r'c:\Users\maxch\MaxProjects\NLP\best_model.h5'
    tflite_path = r'c:\Users\maxch\MaxProjects\NLP\federated_learning\models\traffic_model.tflite'
    header_path = r'c:\Users\maxch\MaxProjects\NLP\federated_learning\models\model.h'
    
    size = convert_to_tflite(model_path, tflite_path, quantize=True)
    
    if size < 250:
        print("✓ Model fits Arduino constraints")
        convert_to_header(tflite_path, header_path)
    else:
        print(f"✗ Model too large ({size:.2f} KB > 250 KB)")
