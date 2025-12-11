#include <ArduinoBLE.h>
#include <TensorFlowLite.h>
#include "model.h"

// TFLite globals
namespace {
  const int kTensorArenaSize = 60000;
  uint8_t tensor_arena[kTensorArenaSize];
  tflite::MicroInterpreter* interpreter = nullptr;
}

BLEService trafficService("19B10000-E8F2-537E-4F6C-D104768A1214");
BLEFloatCharacteristic speedChar("19B10001-E8F2-537E-4F6C-D104768A1214", BLERead | BLENotify);

float sensor_data[10][6];
int data_idx = 0;

void setup() {
  Serial.begin(9600);
  while (!Serial);
  
  if (!BLE.begin()) {
    Serial.println("BLE init failed");
    while (1);
  }
  
  BLE.setLocalName("TrafficSensor");
  BLE.setAdvertisedService(trafficService);
  trafficService.addCharacteristic(speedChar);
  BLE.addService(trafficService);
  BLE.advertise();
  
  // Initialize TFLite model
  static tflite::MicroErrorReporter micro_error_reporter;
  static tflite::AllOpsResolver resolver;
  
  const tflite::Model* model = tflite::GetModel(model_data);
  static tflite::MicroInterpreter static_interpreter(
    model, resolver, tensor_arena, kTensorArenaSize, &micro_error_reporter);
  interpreter = &static_interpreter;
  
  if (interpreter->AllocateTensors() != kTfLiteOk) {
    Serial.println("Tensor allocation failed");
    return;
  }
  
  Serial.println("Edge device ready");
}

void loop() {
  BLEDevice central = BLE.central();
  
  if (central) {
    Serial.print("Connected: ");
    Serial.println(central.address());
    
    while (central.connected()) {
      // Simulate sensor reading (replace with actual OV7670 data)
      float speed = random(20, 80);
      float volume = random(10, 50);
      
      sensor_data[data_idx][0] = speed;
      sensor_data[data_idx][1] = volume;
      sensor_data[data_idx][2] = random(10, 30);
      sensor_data[data_idx][3] = random(5, 15);
      sensor_data[data_idx][4] = hour();
      sensor_data[data_idx][5] = weekday();
      
      data_idx = (data_idx + 1) % 10;
      
      if (data_idx == 0) {
        float prediction = runInference();
        speedChar.writeValue(prediction);
        Serial.print("Predicted speed: ");
        Serial.println(prediction);
      }
      
      delay(5000);
    }
  }
}

float runInference() {
  TfLiteTensor* input = interpreter->input(0);
  
  for (int i = 0; i < 10; i++) {
    for (int j = 0; j < 6; j++) {
      input->data.f[i * 6 + j] = sensor_data[i][j];
    }
  }
  
  if (interpreter->Invoke() != kTfLiteOk) {
    Serial.println("Inference failed");
    return -1;
  }
  
  TfLiteTensor* output = interpreter->output(0);
  return output->data.f[0];
}
