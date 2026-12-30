#include <Arduino.h>
#include <Servo.h>

Servo esc;
const int escPin = 2;

void setup() {
esc.attach(escPin, 1000, 2000);
esc.writeMicroseconds(1500);
delay(2000);
}

void loop() {
  esc.writeMicroseconds(1600); // Forward
  delay(1500);
  esc.writeMicroseconds(1500); // Neutral
  delay(1500);
}  

// 1500 is neutral for the motor
// 1600 is the minimum wheel speed
// >1500 is brake for one tap
// >1500 then 1500 then >1500 is reverse