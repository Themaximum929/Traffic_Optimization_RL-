/*
 * Arduino Camera Debug Tool
 * Tests camera initialization and pin connections
 */

#include <Arduino_OV767X.h>

void setup() {
  Serial.begin(9600);
  while (!Serial) delay(10);
  
  Serial.println("\n=== Arduino Camera Debug Tool ===\n");
  
  // Test 1: Check I2C pins
  Serial.println("Test 1: I2C Communication");
  Serial.println("  SCL (A5) and SDA (A4) should be connected");
  pinMode(A4, INPUT_PULLUP);
  pinMode(A5, INPUT_PULLUP);
  Serial.print("  SDA (A4) state: ");
  Serial.println(digitalRead(A4) ? "HIGH" : "LOW");
  Serial.print("  SCL (A5) state: ");
  Serial.println(digitalRead(A5) ? "HIGH" : "LOW");
  Serial.println();
  
  // Test 2: Check power pins
  Serial.println("Test 2: Power Supply");
  Serial.println("  Camera should have 3.3V and GND connected");
  Serial.println("  WARNING: 5V will damage OV7670!");
  Serial.println();
  
  // Test 3: Check data pins
  Serial.println("Test 3: Data Pins");
  Serial.println("  D9-D2 should be connected to camera D7-D0");
  for (int pin = 2; pin <= 9; pin++) {
    pinMode(pin, INPUT);
    Serial.print("  D");
    Serial.print(pin);
    Serial.print(" state: ");
    Serial.println(digitalRead(pin) ? "HIGH" : "LOW");
  }
  Serial.println();
  
  // Test 4: Check control pins
  Serial.println("Test 4: Control Pins");
  pinMode(A0, INPUT);  // PCLK
  pinMode(A1, INPUT);  // HREF
  pinMode(10, INPUT);  // VSYNC
  pinMode(11, OUTPUT); // XCLK
  
  Serial.print("  PCLK (A0) state: ");
  Serial.println(digitalRead(A0) ? "HIGH" : "LOW");
  Serial.print("  HREF (A1) state: ");
  Serial.println(digitalRead(A1) ? "HIGH" : "LOW");
  Serial.print("  VSYNC (D10) state: ");
  Serial.println(digitalRead(10) ? "HIGH" : "LOW");
  Serial.println();
  
  // Test 5: Try camera initialization
  Serial.println("Test 5: Camera Initialization");
  Serial.println("  Attempting QCIF (176x144) Grayscale...");
  
  if (Camera.begin(QCIF, GRAYSCALE, 1)) {
    Serial.println("  ✓ SUCCESS! Camera initialized");
    Serial.println();
    testCameraCapture();
  } else {
    Serial.println("  ✗ FAILED! Camera init failed");
    Serial.println();
    Serial.println("Troubleshooting:");
    Serial.println("  1. Check all wiring matches pinout");
    Serial.println("  2. Verify camera is OV7670 (not OV7675)");
    Serial.println("  3. Ensure 3.3V power (NOT 5V!)");
    Serial.println("  4. Try different camera module");
    Serial.println("  5. Check I2C address (should be 0x21)");
  }
}

void testCameraCapture() {
  Serial.println("Test 6: Frame Capture");
  
  uint8_t frame[176 * 144];
  
  Serial.println("  Capturing frame...");
  Camera.readFrame(frame);
  
  // Analyze frame data
  int zero_pixels = 0;
  int bright_pixels = 0;
  long sum = 0;
  
  for (int i = 0; i < 176 * 144; i++) {
    sum += frame[i];
    if (frame[i] == 0) zero_pixels++;
    if (frame[i] > 200) bright_pixels++;
  }
  
  float avg = sum / (176.0 * 144.0);
  
  Serial.print("  Average brightness: ");
  Serial.println(avg);
  Serial.print("  Zero pixels: ");
  Serial.println(zero_pixels);
  Serial.print("  Bright pixels (>200): ");
  Serial.println(bright_pixels);
  
  if (zero_pixels > 20000) {
    Serial.println("  ⚠ WARNING: Too many zero pixels - check data pins!");
  } else if (avg < 10 || avg > 245) {
    Serial.println("  ⚠ WARNING: Unusual brightness - check lens cap or lighting");
  } else {
    Serial.println("  ✓ Frame data looks good!");
  }
  
  Serial.println();
  Serial.println("Sample pixels (first 20):");
  Serial.print("  ");
  for (int i = 0; i < 20; i++) {
    Serial.print(frame[i]);
    Serial.print(" ");
  }
  Serial.println();
}

void loop() {
  // Show live pin states every 2 seconds
  delay(2000);
  
  Serial.println("\n--- Live Pin Monitor ---");
  Serial.print("PCLK (A0): ");
  Serial.print(digitalRead(A0) ? "HIGH" : "LOW");
  Serial.print(" | HREF (A1): ");
  Serial.print(digitalRead(A1) ? "HIGH" : "LOW");
  Serial.print(" | VSYNC (D10): ");
  Serial.println(digitalRead(10) ? "HIGH" : "LOW");
  
  // If camera initialized, show continuous stats
  if (Camera.begin(QCIF, GRAYSCALE, 1)) {
    uint8_t sample[100];
    Camera.readFrame(sample);
    
    int sum = 0;
    for (int i = 0; i < 100; i++) sum += sample[i];
    
    Serial.print("Sample brightness: ");
    Serial.println(sum / 100);
  }
}
