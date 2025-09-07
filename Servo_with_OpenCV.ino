#include <Servo.h>

Servo myServo; // Create a Servo object
int angle = 0; // Variable to store the received angle

void setup() {
  Serial.begin(9600);  // Initialize serial communication
  myServo.attach(9);   // Attach servo to pin 9
  myServo.write(90);   // Set initial position to 90 degrees
}

void loop() {
  if (Serial.available() > 0) {
    angle = Serial.parseInt();  // Read the angle from serial input
    if (angle >= 0 && angle <= 180) {
      myServo.write(angle);     // Set servo to the received angle
    }
  }
}
