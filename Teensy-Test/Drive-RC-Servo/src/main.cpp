#include <Arduino.h>
#include <Servo.h>

// The pin the servo is connected to to drive
const int servo_pin = 2;

Servo drive_servo;

// Base Servo Angle
const int base_angle = 140;
const int max_steering_difference = 30;

void setup() {
  drive_servo.attach(servo_pin);
}

void loop() {
  drive_servo.write(base_angle-max_steering_difference);
  delay(1000);
  drive_servo.write(base_angle);
  delay(1000);
  drive_servo.write(base_angle+max_steering_difference);
  delay(1000);
  drive_servo.write(base_angle);
  delay(1000);
}