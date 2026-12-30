#include <Arduino.h>
#include <Servo.h>

// Servo signal pin on the MCU-Carrier. Pin 2 is the ESC, never drive it from here
const int servo_pin = 3;

Servo drive_servo;

// Base Servo Angle
const int base_angle = 140;
const int max_steering_difference = 30;

void setup() {
  drive_servo.attach(servo_pin);
}

void loop() {
  // center -> right
  for (int i = 0; i <= max_steering_difference; i++) {
    drive_servo.write(base_angle + i);
    delay(20);
  }
  // right -> left
  for (int i = max_steering_difference; i >= -max_steering_difference; i--) {
    drive_servo.write(base_angle + i);
    delay(20);
  }
  // left -> center
  for (int i = -max_steering_difference; i <= 0; i++) {
    drive_servo.write(base_angle + i);
    delay(20);
  }
}