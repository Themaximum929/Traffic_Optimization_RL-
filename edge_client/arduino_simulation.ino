/*
 * Arduino 33 BLE - Traffic Simulation with TFLite
 * Simulates traffic data, runs TFLite inference, sends updates to server
 */

#include <WiFiNINA.h>
#include <ArduinoJson.h>
#include <TensorFlowLite.h>
#include "edge_model.h"  // Generated from verify_edge_model.py

// WiFi Configuration
const char* WIFI_SSID = "YOUR_WIFI_SSID";
const char* WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";
const char* SERVER_IP = "192.168.1.100";
const int SERVER_PORT = 5000;

// Device Configuration
const char* DEVICE_ID = "arduino_sim_001";

// TFLite Configuration
namespace {
  constexpr int kTensorArenaSize = 60000;
  uint8_t tensor_arena[kTensorArenaSize];
  tflite::MicroErrorReporter micro_error_reporter;
  tflite::MicroInterpreter* interpreter = nullptr;
}

// Traffic data buffer
float traffic_data[10][6];
int data_index = 0;
unsigned long last_update = 0;

void setup() {
  Serial.begin(115200);
  while (!Serial) delay(10);
  
  Serial.println("=== Arduino FL Client (Simulation) ===");
  
  // Initialize TFLite
  initTFLite();
  
  // Connect WiFi
  connectWiFi();
  
  // Register with server
  registerWithServer();
  
  Serial.println("✓ Setup complete. Starting FL training...\n");
}

void loop() {
  // Generate simulated traffic data
  generateTrafficData();
  
  // Every 10 samples, perform FL round
  if (data_index == 0 && millis() - last_update > 30000) {
    performFLRound();
    last_update = millis();
  }
  
  delay(5000);
}

void initTFLite() {
  Serial.println("Initializing TFLite model...");
  
  const tflite::Model* model = tflite::GetModel(edge_model_data);
  if (model->version() != TFLITE_SCHEMA_VERSION) {
    Serial.println("Model schema mismatch!");
    return;
  }
  
  static tflite::MicroMutableOpResolver<10> resolver;
  resolver.AddFullyConnected();
  resolver.AddSoftmax();
  resolver.AddReshape();
  
  static tflite::MicroInterpreter static_interpreter(
    model, resolver, tensor_arena, kTensorArenaSize, &micro_error_reporter);
  interpreter = &static_interpreter;
  
  if (interpreter->AllocateTensors() != kTfLiteOk) {
    Serial.println("Tensor allocation failed!");
    return;
  }
  
  Serial.println("✓ TFLite model loaded");
}

void generateTrafficData() {
  // Simulate realistic traffic patterns
  int current_hour = hour();
  bool is_rush_hour = (current_hour >= 7 && current_hour <= 9) || 
                      (current_hour >= 17 && current_hour <= 19);
  
  float base_speed, base_volume;
  
  if (is_rush_hour) {
    base_speed = 35.0;
    base_volume = 40.0;
  } else {
    base_speed = 55.0;
    base_volume = 20.0;
  }
  
  // Add random variation
  traffic_data[data_index][0] = base_speed + random(-10, 10);    // Speed
  traffic_data[data_index][1] = base_volume + random(-5, 5);     // Volume
  traffic_data[data_index][2] = random(10, 30);                  // Occupancy
  traffic_data[data_index][3] = current_hour;                    // Hour
  traffic_data[data_index][4] = day();                           // Day
  traffic_data[data_index][5] = random(0, 3);                    // Weather
  
  Serial.print("Sample ");
  Serial.print(data_index);
  Serial.print(": Speed=");
  Serial.print(traffic_data[data_index][0]);
  Serial.print(" km/h, Volume=");
  Serial.println(traffic_data[data_index][1]);
  
  data_index = (data_index + 1) % 10;
}

void performFLRound() {
  Serial.println("\n=== FL Round ===");
  
  // Run TFLite inference
  float prediction = runInference();
  Serial.print("Predicted speed: ");
  Serial.print(prediction);
  Serial.println(" km/h");
  
  // Extract model weights
  float* weights = extractWeights();
  
  // Send update to server
  sendUpdateToServer(weights);
  
  Serial.println("✓ FL round complete\n");
}

float runInference() {
  // Prepare input
  TfLiteTensor* input = interpreter->input(0);
  for (int i = 0; i < 10; i++) {
    for (int j = 0; j < 6; j++) {
      input->data.f[i * 6 + j] = traffic_data[i][j];
    }
  }
  
  // Run inference
  if (interpreter->Invoke() != kTfLiteOk) {
    Serial.println("Inference failed!");
    return -1.0;
  }
  
  // Get output
  TfLiteTensor* output = interpreter->output(0);
  return output->data.f[0];
}

float* extractWeights() {
  // Extract model weights for FL update
  static float weights[7];
  
  // Get weights from first layer (simplified)
  TfLiteTensor* output = interpreter->output(0);
  for (int i = 0; i < 7; i++) {
    weights[i] = output->data.f[i % output->dims->data[0]];
  }
  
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
  
  Serial.println("✓ Registered");
}

void sendUpdateToServer(float* weights) {
  Serial.println("Sending update...");
  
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
