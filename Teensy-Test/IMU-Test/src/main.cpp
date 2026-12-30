#include <Arduino.h>
#include <SPI.h>
#include <Adafruit_BNO08x.h>

// BNO085 over SPI, pins from the MCU-Carrier schematic.
// These are Teensy pin names, not the 1-67 symbol pin numbers.
// P0 and P1 are tied to 3.3V on the board, which selects SPI mode.
const int imu_cs_pin = 10;
const int imu_int_pin = 9;
const int imu_reset_pin = 26;
// SPI0 defaults: MOSI = 11, MISO = 12, SCK = 13
// SCK is also the onboard LED, so don't use LED_BUILTIN here.

const uint32_t report_interval_us = 10000; // 100 Hz from the IMU
const uint32_t print_interval_ms = 100;    // 10 Hz to the serial monitor
const uint32_t data_timeout_ms = 1000;

Adafruit_BNO08x imu(imu_reset_pin);
sh2_SensorValue_t event;

float yaw = 0, pitch = 0, roll = 0;       // degrees
float accel_x = 0, accel_y = 0, accel_z = 0; // m/s^2, includes gravity
float gyro_x = 0, gyro_y = 0, gyro_z = 0;    // deg/s

bool got_rotation = false, got_accel = false, got_gyro = false;
uint32_t last_data_ms = 0;
uint32_t last_print_ms = 0;

void enableReports() {
  // Game rotation vector skips the magnetometer, so the motor can't
  // disturb it. Yaw is relative to startup, not to north.
  if (!imu.enableReport(SH2_GAME_ROTATION_VECTOR, report_interval_us))
    Serial.println("Could not enable rotation report");
  if (!imu.enableReport(SH2_ACCELEROMETER, report_interval_us))
    Serial.println("Could not enable accelerometer report");
  if (!imu.enableReport(SH2_GYROSCOPE_CALIBRATED, report_interval_us))
    Serial.println("Could not enable gyroscope report");
}

void updateAngles(float w, float x, float y, float z) {
  roll = atan2f(2 * (w * x + y * z), 1 - 2 * (x * x + y * y)) * RAD_TO_DEG;
  pitch = asinf(constrain(2 * (w * y - z * x), -1.0f, 1.0f)) * RAD_TO_DEG;
  yaw = atan2f(2 * (w * z + x * y), 1 - 2 * (y * y + z * z)) * RAD_TO_DEG;
}

void setup() {
  Serial.begin(115200);
  while (!Serial && millis() < 4000) {
  }
  Serial.println("BNO085 IMU test (SPI)");

  while (!imu.begin_SPI(imu_cs_pin, imu_int_pin)) {
    Serial.println("BNO085 not found, check power and wiring. Retrying...");
    sh2_close(); // the library can't start again until this is closed
    delay(1000);
  }
  Serial.println("BNO085 found");

  enableReports();
  last_data_ms = millis();
}

void loop() {
  // The IMU forgets its enabled reports whenever it resets
  if (imu.wasReset()) {
    Serial.println("IMU reset, enabling reports");
    enableReports();
  }

  if (imu.getSensorEvent(&event)) {
    last_data_ms = millis();
    switch (event.sensorId) {
    case SH2_GAME_ROTATION_VECTOR:
      updateAngles(event.un.gameRotationVector.real,
                   event.un.gameRotationVector.i,
                   event.un.gameRotationVector.j,
                   event.un.gameRotationVector.k);
      got_rotation = true;
      break;
    case SH2_ACCELEROMETER:
      accel_x = event.un.accelerometer.x;
      accel_y = event.un.accelerometer.y;
      accel_z = event.un.accelerometer.z;
      got_accel = true;
      break;
    case SH2_GYROSCOPE_CALIBRATED:
      gyro_x = event.un.gyroscope.x * RAD_TO_DEG;
      gyro_y = event.un.gyroscope.y * RAD_TO_DEG;
      gyro_z = event.un.gyroscope.z * RAD_TO_DEG;
      got_gyro = true;
      break;
    }
  }

  if (millis() - last_data_ms > data_timeout_ms) {
    Serial.println("No data from the IMU for 1 second");
    last_data_ms = millis();
    got_rotation = got_accel = got_gyro = false; // don't print old values
  }

  if (got_rotation && got_accel && got_gyro &&
      millis() - last_print_ms >= print_interval_ms) {
    last_print_ms = millis();
    Serial.printf("Yaw %7.1f  Pitch %6.1f  Roll %7.1f deg | "
                  "Accel %6.2f %6.2f %6.2f m/s^2 | "
                  "Gyro %7.1f %7.1f %7.1f deg/s\n",
                  yaw, pitch, roll, accel_x, accel_y, accel_z, gyro_x, gyro_y,
                  gyro_z);
  }
}

// Expected results:
// Flat and still: pitch and roll near 0, accel Z near +9.8, gyro near 0
// Turn left (counterclockwise from above): yaw goes up, gyro Z is positive
