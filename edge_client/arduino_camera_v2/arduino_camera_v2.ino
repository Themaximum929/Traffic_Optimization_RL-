/*
 * Arduino BLE 33 Sense + Camera - Traffic Speed Estimation
 * Compatible with current FL system (sends via Serial to Python gateway)
 * Uses camera to detect vehicle density and estimate speed
 */

#include <Arduino_OV767X.h>
#include <ArduinoJson.h>

// Camera Configuration
const int CAMERA_WIDTH = 176;
const int CAMERA_HEIGHT = 144;
const int FRAME_SIZE = CAMERA_WIDTH * CAMERA_HEIGHT;

// Traffic estimation parameters
const int BRIGHTNESS_THRESHOLD = 100;  // Detect bright objects (vehicles)
const int MOTION_THRESHOLD = 30;       // Detect movement between frames

// Frame buffers for motion detection
uint8_t prev_frame[FRAME_SIZE];
uint8_t curr_frame[FRAME_SIZE];
bool first_frame = true;

// Tunnel configuration
const char* TUNNEL = "CHT";

void setup() {
  Serial.begin(9600);
  while (!Serial) delay(10);
  
  Serial.println("=== Arduino Camera Traffic Monitor ===");
  
  // Initialize Camera (QCIF = 176x144, Grayscale)
  if (!Camera.begin(QCIF, GRAYSCALE, 1)) {
    Serial.println("{\"error\":\"Camera init failed\"}");
    while (1) delay(1000);
  }
  
  Serial.println("{\"status\":\"Camera initialized\"}");
  delay(2000);
}

void loop() {
  // Capture frame
  Camera.readFrame(curr_frame);
  
  // Calculate traffic metrics from image
  int vehicle_density = detectVehicleDensity();
  int motion_level = detectMotion();
  
  // Estimate speed based on density and motion
  float estimated_speed = estimateSpeed(vehicle_density, motion_level);
  float pred_15min = estimated_speed - 2.0;
  float pred_30min = estimated_speed - 5.0;
  
  // Determine congestion level
  String congestion = getCongestionLevel(estimated_speed);
  
  // Send JSON data via Serial to Python gateway
  StaticJsonDocument<256> doc;
  doc["tunnel"] = TUNNEL;
  doc["speed"] = estimated_speed;
  doc["predicted_15min"] = pred_15min;
  doc["predicted_30min"] = pred_30min;
  doc["congestion"] = congestion;
  doc["vehicle_density"] = vehicle_density;
  doc["motion_level"] = motion_level;
  
  serializeJson(doc, Serial);
  Serial.println();
  
  // Copy current frame to previous for next motion detection
  memcpy(prev_frame, curr_frame, FRAME_SIZE);
  first_frame = false;
  
  delay(10000);  // Send update every 10 seconds
}

int detectVehicleDensity() {
  /*
   * Detect vehicle density by counting bright pixels
   * Vehicles (especially headlights/taillights) appear as bright spots
   */
  int bright_pixel_count = 0;
  int sample_step = 10;  // Sample every 10th pixel for speed
  
  for (int i = 0; i < FRAME_SIZE; i += sample_step) {
    if (curr_frame[i] > BRIGHTNESS_THRESHOLD) {
      bright_pixel_count++;
    }
  }
  
  // Normalize to 0-100 scale
  int density = map(bright_pixel_count, 0, FRAME_SIZE / sample_step, 0, 100);
  return constrain(density, 0, 100);
}

int detectMotion() {
  /*
   * Detect motion by comparing current frame with previous frame
   * More motion = faster traffic flow
   */
  if (first_frame) return 50;  // Default for first frame
  
  int motion_pixels = 0;
  int sample_step = 20;  // Sample every 20th pixel
  
  for (int i = 0; i < FRAME_SIZE; i += sample_step) {
    int diff = abs(curr_frame[i] - prev_frame[i]);
    if (diff > MOTION_THRESHOLD) {
      motion_pixels++;
    }
  }
  
  // Normalize to 0-100 scale
  int motion = map(motion_pixels, 0, FRAME_SIZE / sample_step, 0, 100);
  return constrain(motion, 0, 100);
}

float estimateSpeed(int density, int motion) {
  /*
   * Estimate traffic speed based on:
   * - High density + Low motion = Congestion (slow speed)
   * - Low density + High motion = Free flow (fast speed)
   * - Medium density + Medium motion = Moderate speed
   */
  
  // Base speed calculation
  float base_speed = 70.0;  // Max speed (free flow)
  
  // Reduce speed based on density (more vehicles = slower)
  base_speed -= (density * 0.4);  // Up to -40 km/h for max density
  
  // Adjust based on motion (more motion = faster)
  base_speed += (motion * 0.2);   // Up to +20 km/h for max motion
  
  // Add time-of-day variation (rush hour simulation)
  unsigned long time_ms = millis();
  int hour = (time_ms / 3600000) % 24;
  
  if ((hour >= 7 && hour <= 9) || (hour >= 17 && hour <= 19)) {
    base_speed -= 10.0;  // Rush hour penalty
  }
  
  // Add small random variation
  base_speed += random(-3, 4);
  
  // Constrain to realistic range
  return constrain(base_speed, 20.0, 80.0);
}

String getCongestionLevel(float speed) {
  if (speed < 35.0) return "Heavy";
  if (speed < 50.0) return "Moderate";
  return "Light";
}
