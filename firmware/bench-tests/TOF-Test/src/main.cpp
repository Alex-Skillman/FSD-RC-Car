#include <Arduino.h>
#include <VL53L0X.h>
#include <Wire.h>

// Tests two VL53L0X distance sensors (Front Left and Front Right), pins from the MCU-Carrier schematic.
// These are Teensy pin names, not the 1-67 symbol pin numbers.
//
// WARNING: the sensors are powered from 5V, but Teensy 4.1 pins are 3.3V only.
// Many sensor modules pull SDA, SCL and XShut up to their supply voltage.
// Check those lines are at 3.3V or less before connecting the Teensy.
//
// Both sensors start at address 0x29, so each one needs a new address.
// They are held off with XShut, then turned on and moved one at a time.

const int scl_pin = 16; // SCL1
const int sda_pin = 17; // SDA1

const uint8_t default_address = 0x29;
const uint8_t front_address = 0x36;
const uint16_t max_range_mm = 2000; // anything above this is not a real reading
const uint32_t print_interval_ms = 100;

struct TofSensor {
  const char *name;
  int xshut_pin;
  uint8_t address;
  VL53L0X driver;
  bool ready;
};

TofSensor sensors[] = {
    {"Front Left", 33, 0x32, VL53L0X(), false},
    {"Front Right", 32, 0x33, VL53L0X(), false},
};

uint32_t last_print_ms = 0;

bool deviceAt(uint8_t address) {
  Wire1.beginTransmission(address);
  return Wire1.endTransmission() == 0;
}

// The middle front sensor is a VL53L1X on the same bus with no XShut wire. This
// library can't read it, but if it is plugged in it has to be moved off 0x29.
void moveFrontSensor() {
  if (deviceAt(front_address)) {
    Serial.println("Front: VL53L1X present (not read by this test)");
    return;
  }
  if (!deviceAt(default_address)) {
    return; // not plugged in, which is fine for this test
  }

  // Model ID register 0x010F reads 0xEA on a VL53L1X
  Wire1.beginTransmission(default_address);
  Wire1.write(0x01);
  Wire1.write(0x0F);
  Wire1.endTransmission();
  Wire1.requestFrom(default_address, (uint8_t)1);
  int model_id = Wire1.available() ? Wire1.read() : -1;
  if (model_id != 0xEA) {
    Serial.printf("Front: not a VL53L1X (model ID 0x%02X)\n", model_id & 0xFF);
    return;
  }

  // Address register 0x0001
  Wire1.beginTransmission(default_address);
  Wire1.write(0x00);
  Wire1.write(0x01);
  Wire1.write(front_address);
  Wire1.endTransmission();
  Serial.println(deviceAt(front_address)
                     ? "Front: VL53L1X present (not read by this test)"
                     : "Front: VL53L1X address change failed");
}

void startSensor(TofSensor &sensor) {
  // Release the pin instead of driving it high, the module pulls it up
  pinMode(sensor.xshut_pin, INPUT);
  delay(10);

  sensor.driver.setBus(&Wire1);
  sensor.driver.setAddress(sensor.address);
  sensor.driver.setTimeout(200);

  if (!deviceAt(sensor.address)) {
    Serial.printf("%s: not found\n", sensor.name);
  } else {
    sensor.ready = sensor.driver.init();
    Serial.printf("%s: %s\n", sensor.name, sensor.ready ? "OK" : "init failed");
  }

  if (sensor.ready) {
    sensor.driver.startContinuous();
  } else {
    // Turn it back off so it can't clash with the next sensor
    digitalWrite(sensor.xshut_pin, LOW);
    pinMode(sensor.xshut_pin, OUTPUT);
  }
}

void setup() {
  // Hold both sensors in shutdown
  for (TofSensor &sensor : sensors) {
    digitalWrite(sensor.xshut_pin, LOW);
    pinMode(sensor.xshut_pin, OUTPUT);
  }

  Serial.begin(115200);
  while (!Serial && millis() < 4000) {
  }
  Serial.println("VL53L0X distance sensor test");

  Wire1.setSCL(scl_pin);
  Wire1.setSDA(sda_pin);
  Wire1.begin();
  delay(10);

  moveFrontSensor();
  for (TofSensor &sensor : sensors) {
    startSensor(sensor);
  }
}

void loop() {
  if (millis() - last_print_ms < print_interval_ms) {
    return;
  }
  last_print_ms = millis();

  for (TofSensor &sensor : sensors) {
    Serial.printf("%s: ", sensor.name);
    if (!sensor.ready) {
      Serial.print("missing");
    } else {
      uint16_t distance_mm = sensor.driver.readRangeContinuousMillimeters();
      if (sensor.driver.timeoutOccurred() || sensor.driver.last_status != 0) {
        Serial.print("no reply");
      } else if (distance_mm > max_range_mm) {
        Serial.print("out of range");
      } else {
        Serial.printf("%4u mm", distance_mm);
      }
    }
    Serial.print("  ");
  }
  Serial.println();
}

// Expected results:
// Hold a hand in front of one sensor and only that distance should drop
// "missing" means it wasn't found at startup, so check its wiring and restart
