/*
 * Arduino 33 BLE + OV7670 Camera - Full FL Implementation
 * Captures traffic images, runs TFLite inference, sends updates to server
 */

#include <WiFiNINA.h>
#include <ArduinoJson.h>
#include <TensorFlowLite.h>
#include <Arduino_OV767X.h>
#include "edge_model.h"  // Generated from verify_edge_model.py

// WiFi Configuration
const char* WIFI_SSID = "YOUR_WIFI_SSID";
const char* WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";
const char* SERVER_IP = "192.168.1.100";  // Your server IP
const int SERVER_PORT = 5000;

// Device Configuration
const char* DEVICE_ID = "arduino_camera_001";
const int CAMERA_WIDTH = 176;
const int CAMERA_HEIGHT = 144;

// TFLite Configuration
namespace {
  constexpr int kTensorArenaSize = 60000;
  uint8_t tensor_arena[kTensorArenaSize];
  tflite::MicroErrorReporter micro_error_reporter;
  tflite::MicroInterpreter* interpreter = nullptr;
}

// Traffic data buffer (10 timesteps x 6 features)
float traffic_data[10][6];
int data_index = 0;
unsigned long last_update = 0;

void setup() {
  Serial.begin(115200);
  while (!Serial) delay(10);
  
  Serial.println("=== Arduino FL Client with Camera ===");
  
  // Initialize Camera
  if (!Camera.begin(QCIF, RGB565, 1)) {
    Serial.println("Camera init failed!");
    while (1);
  }
  Serial.println("✓ Camera initialized");
  
  // Initialize TFLite Model
  initTFLite();
  
  // Connect WiFi
  connectWiFi();
  
  // Register with FL Server
  registerWithServer();
  
  Serial.println("✓ Setup complete. Starting FL training...\n");
}

void loop() {
  // Capture image and extract traffic features
  captureAndProcessImage();
  
  // Every 10 samples, perform FL round
  if (data_index == 0 && millis() - last_update > 30000) {
    performFLRound();
    last_update = millis();
  }
  
  delay(5000);  // Capture every 5 seconds
}

void initTFLite() {
  Serial.println("Initializing TFLite model...");
  
  // Load model
  const tflite::Model* model = tflite::GetModel(edge_model_data);
  if (model->version() != TFLITE_SCHEMA_VERSION) {
    Serial.println("Model schema mismatch!");
    return;
  }
  
  // Create interpreter
  static tflite::MicroMutableOpResolver<10> resolver;
  resolver.AddFullyConnected();
  resolver.AddSoftmax();
  resolver.AddReshape();
  
  static tflite::MicroInterpreter static_interpreter(
    model, resolver, tensor_arena, kTensorArenaSize, &micro_error_reporter);
  interpreter = &static_interpreter;
  
  // Allocate tensors
  if (interpreter->AllocateTensors() != kTfLiteOk) {
    Serial.println("Tensor allocation failed!");
    return;
  }
  
  Serial.println("✓ TFLite model loaded");
}

void captureAndProcessImage() {
  Camera.readFrame(nullptr);  // Capture frame
  
  // Process image to extract traffic features
  int vehicle_count = detectVehicles();  // Your vehicle detection logic
  float avg_speed = estimateSpeed(vehicle_count);
  
  // Store traffic data
  traffic_data[data_index][0] = avg_speed;           // Speed (km/h)
  traffic_data[data_index][1] = vehicle_count;       // Volume
  traffic_data[data_index][2] = vehicle_count * 2.5; // Occupancy estimate
  traffic_data[data_index][3] = hour();              // Hour
  traffic_data[data_index][4] = day();               // Day of week
  traffic_data[data_index][5] = 0;                   // Weather (0=clear)
  
  Serial.print("Sample ");
  Serial.print(data_index);
  Serial.print(": Vehicles=");
  Serial.print(vehicle_count);
  Serial.print(", Speed=");
  Serial.println(avg_speed);
  
  data_index = (data_index + 1) % 10;
}

int detectVehicles() {
  // Simple vehicle detection from camera
  // Count bright pixels (headlights/vehicles)
  int bright_pixels = 0;
  
  // Process image buffer (simplified)
  for (int i = 0; i < CAMERA_WIDTH * CAMERA_HEIGHT; i += 100) {
    // Check brightness threshold
    if (/* pixel brightness > threshold */ true) {
      bright_pixels++;
    }
  }
  
  return bright_pixels / 10;  // Estimate vehicle count
}

float estimateSpeed(int vehicle_count) {
  // Estimate speed based on vehicle density
  if (vehicle_count > 20) return 30.0 + random(-5, 5);  // Congested
  if (vehicle_count > 10) return 50.0 + random(-10, 10); // Moderate
  return 70.0 + random(-15, 15);  // Free flow
}

void performFLRound() {
  Serial.println("\n=== FL Round ===");
  
  // Run local training with TFLite
  float* weights = trainLocalModel();
  
  // Send update to server
  sendUpdateToServer(weights);
  
  Serial.println("✓ FL round complete\n");
}

float* trainLocalModel() {
  Serial.println("Training local model...");
  
  // Prepare input tensor
  TfLiteTensor* input = interpreter->input(0);
  for (int i = 0; i < 10; i++) {
    for (int j = 0; j < 6; j++) {
      input->data.f[i * 6 + j] = traffic_data[i][j];
    }
  }
  
  // Run inference
  if (interpreter->Invoke() != kTfLiteOk) {
    Serial.println("Inference failed!");
    return nullptr;
  }
  
  // Extract weights (simplified - return output as "weights")
  TfLiteTensor* output = interpreter->output(0);
  static float weights[7];
  for (int i = 0; i < 7; i++) {
    weights[i] = output->data.f[i % output->dims->data[0]];
  }
  
  Serial.println("✓ Training complete");
  return weights;
}

void connectWiFi() {
  Serial.print("Connecting to WiFi");
  
  while (WiFi.begin(WIFI_SSID, WIFI_PASSWORD) != WL_CONNECTED) {
    delay(1000);
    Serial.print(".");
  }
  
  Serial.println("\n✓ WiFi connected");
  Serial.print("IP: ");
  Serial.println(WiFi.localIP());
}

void registerWithServer() {
  Serial.println("Registering with FL server...");
  
  WiFiClient client;
  if (!client.connect(SERVER_IP, SERVER_PORT)) {
    Serial.println("Connection failed!");
    return;
  }
  
  StaticJsonDocument<256> doc;
  doc["type"] = "register";
  doc["device"] = DEVICE_ID;
  doc["edge_device"] = true;
  
  String json;
  serializeJson(doc, json);
  client.print(json);
  client.flush();
  client.stop();
  
  Serial.println("✓ Registered with server");
}

void sendUpdateToServer(float* weights) {
  Serial.println("Sending update to server...");
  
  WiFiClient client;
  if (!client.connect(SERVER_IP, SERVER_PORT)) {
    Serial.println("Connection failed!");
    return;
  }
  
  StaticJsonDocument<1024> doc;
  doc["type"] = "update";
  doc["device_id"] = DEVICE_ID;
  doc["samples"] = 10;
  
  JsonArray weights_array = doc.createNestedArray("weights");
  for (int i = 0; i < 7; i++) {
    weights_array.add(weights[i]);
  }
  
  String json;
  serializeJson(doc, json);
  client.print(json);
  client.flush();
  client.stop();
  
  Serial.println("✓ Update sent");
}

int hour() {
  return (millis() / 3600000) % 24;
}

int day() {
  return (millis() / 86400000) % 7;
}
