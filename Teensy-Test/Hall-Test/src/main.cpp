#include <Arduino.h>

// A3144 Hall effect switch test.
// Pin 4 is a free pin on the MCU-Carrier, the schematic doesn't wire J18 yet.
//
// The A3144 needs 4.5V or more, so power it from 5V. Its output only pulls low,
// so the Teensy's internal pull-up keeps the signal at 3.3V.
// WARNING: a sensor module with its own pull-up resistor to 5V would put 5V on
// this pin. Teensy 4.1 pins are 3.3V only.
const int hall_pin = 4;

const uint32_t magnets_per_rev = 1; // magnets on the wheel or shaft
const uint32_t print_interval_ms = 200;
const uint32_t stopped_timeout_us = 2000000; // no pulse for 2 s means stopped

volatile uint32_t pulse_count = 0;
volatile uint32_t last_pulse_us = 0;
volatile uint32_t pulse_period_us = 0; // 0 until there are two pulses

uint32_t last_print_ms = 0;

// Output goes low when a magnet arrives
void onMagnet() {
  uint32_t now = micros();
  if (pulse_count > 0) {
    pulse_period_us = now - last_pulse_us;
  }
  last_pulse_us = now;
  pulse_count = pulse_count + 1;
}

void setup() {
  pinMode(hall_pin, INPUT_PULLUP);

  Serial.begin(115200);
  while (!Serial && millis() < 4000) {
  }
  Serial.println("A3144 Hall effect sensor test");

  attachInterrupt(digitalPinToInterrupt(hall_pin), onMagnet, FALLING);
}

void loop() {
  if (millis() - last_print_ms < print_interval_ms) {
    return;
  }
  last_print_ms = millis();

  // Copy the values together so a pulse can't change them halfway through
  noInterrupts();
  uint32_t count = pulse_count;
  uint32_t period_us = pulse_period_us;
  uint32_t since_pulse_us = micros() - last_pulse_us;
  interrupts();

  float rpm = 0;
  if (period_us > 0 && period_us < stopped_timeout_us &&
      since_pulse_us < stopped_timeout_us) {
    rpm = 60000000.0f / ((float)period_us * magnets_per_rev);
  }

  bool magnet_present = digitalRead(hall_pin) == LOW;
  Serial.printf("Magnet: %s  Pulses: %lu  RPM: %.1f\n",
                magnet_present ? "YES" : "no ", (unsigned long)count, rpm);
}

// Expected results:
// Magnet close to the sensor: "YES", and Pulses goes up by one each time
// Only one pole works. If nothing happens, flip the magnet over
