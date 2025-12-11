/*
 * Simplified Arduino 33 BLE Client for FL System
 * No camera required - uses sensor simulation
 */

#include <WiFiNINA.h>
#include <ArduinoJson.h>

// WiFi credentials
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

// Server config
const char* server_ip = "192.168.1.100";  // Your PC IP
const int server_port = 5000;

// Device info
const char* device_id = "arduino_001";

// Sensor data buffer
float sensor_data[10][6];
int data_idx = 0;

void setup() {
  Serial.begin(115200);
  while (!Serial) delay(10);
  
  Serial.println("Arduino FL Client Starting...");
  
  // Connect to WiFi
  connectWiFi();
  
  // Register with server
  registerWithServer();
  
  Serial.println("Setup complete. Starting FL training...");
}

void loop() {
  // Collect sensor data (simulated)
  collectSensorData();
  
  // Every 10 samples, train and send update
  if (data_idx == 0) {
    Serial.println("\n--- FL Round ---");
    
    // Simulate local training
    float* weights = simulateTraining();
    
    // Send update to server
    sendUpdate(weights, 10);
    
    Serial.println("Update sent. Waiting 30s...");
    delay(30000);  // Wait 30 seconds
  }
  
  delay(5000);  // Collect data every 5 seconds
}

void connectWiFi() {
  Serial.print("Connecting to WiFi...");
  
  while (WiFi.begin(ssid, password) != WL_CONNECTED) {
    delay(1000);
    Serial.print(".");
  }
  
  Serial.println("\nWiFi connected!");
  Serial.print("IP: ");
  Serial.println(WiFi.localIP());
}

void registerWithServer() {
  Serial.println("Registering with FL server...");
  
  WiFiClient client;
  if (!client.connect(server_ip, server_port)) {
    Serial.println("Connection failed!");
    return;
  }
  
  // Send registration message
  StaticJsonDocument<200> doc;
  doc["type"] = "register";
  doc["device"] = device_id;
  doc["edge_device"] = true;
  
  String json;
  serializeJson(doc, json);
  client.print(json);
  client.stop();
  
  Serial.println("Registered successfully!");
}

void collectSensorData() {
  // Simulate traffic sensor readings
  // In real implementation: read from OV7670 camera or other sensors
  
  sensor_data[data_idx][0] = random(20, 80);  // speed (km/h)
  sensor_data[data_idx][1] = random(10, 50);  // volume (vehicles)
  sensor_data[data_idx][2] = random(10, 30);  // occupancy (%)
  sensor_data[data_idx][3] = hour();          // hour of day
  sensor_data[data_idx][4] = weekday();       // day of week
  sensor_data[data_idx][5] = random(0, 3);    // weather (0=clear, 1=rain, 2=heavy)
  
  Serial.print("Sample ");
  Serial.print(data_idx);
  Serial.print(": Speed=");
  Serial.println(sensor_data[data_idx][0]);
  
  data_idx = (data_idx + 1) % 10;
}

float* simulateTraining() {
  // Simulate model training (simplified)
  // In real implementation: use TFLite Micro
  
  static float weights[7];  // Simplified weight vector
  
  for (int i = 0; i < 7; i++) {
    weights[i] = random(-100, 100) / 100.0;
  }
  
  Serial.println("Local training complete");
  return weights;
}

void sendUpdate(float* weights, int num_samples) {
  Serial.println("Sending update to server...");
  
  WiFiClient client;
  if (!client.connect(server_ip, server_port)) {
    Serial.println("Connection failed!");
    return;
  }
  
  // Build JSON message
  StaticJsonDocument<1024> doc;
  doc["type"] = "update";
  doc["device_id"] = device_id;
  doc["samples"] = num_samples;
  
  JsonArray weights_array = doc.createNestedArray("weights");
  for (int i = 0; i < 7; i++) {
    weights_array.add(weights[i]);
  }
  
  String json;
  serializeJson(doc, json);
  client.print(json);
  client.stop();
  
  Serial.println("Update sent!");
}

int hour() {
  return (millis() / 3600000) % 24;  // Simulate hour
}

int weekday() {
  return (millis() / 86400000) % 7;  // Simulate day of week
}
