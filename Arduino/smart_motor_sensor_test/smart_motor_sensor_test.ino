
#include <OneWire.h>
#include <DallasTemperature.h>

// Sensor pin configuration
#define ONE_WIRE_BUS D2
#define VIBRATION_PIN D5

// DS18B20 setup
OneWire oneWire(ONE_WIRE_BUS);
DallasTemperature temperatureSensor(&oneWire);

// Vibration counter
volatile unsigned long vibrationCount = 0;
volatile unsigned long lastTrigger = 0;

// Count vibration events
void ICACHE_RAM_ATTR countVibration() {
  unsigned long now = micros();

  // Ignore repeated triggers within 20 ms
  if (now - lastTrigger > 20000) {
    vibrationCount++;
    lastTrigger = now;
  }
}

void setup() {
  Serial.begin(115200);

  temperatureSensor.begin();

  pinMode(VIBRATION_PIN, INPUT_PULLUP);

  attachInterrupt(
    digitalPinToInterrupt(VIBRATION_PIN),
    countVibration,
    FALLING
  );

  Serial.println();
  Serial.println("SMART MOTOR SENSOR TEST");
  Serial.println("System starting...");
  Serial.println("Time_ms,Temperature_C,Vibration_Count");
}

void loop() {
  static unsigned long previousTime = 0;

  if (millis() - previousTime >= 2000) {
    previousTime = millis();

    // Read temperature
    temperatureSensor.requestTemperatures();
    float temperature =
      temperatureSensor.getTempCByIndex(0);

    // Safely read and reset vibration counter
    noInterrupts();
    unsigned long count = vibrationCount;
    vibrationCount = 0;
    interrupts();

    // Display results
    Serial.print(millis());
    Serial.print(",");

    if (temperature == DEVICE_DISCONNECTED_C) {
      Serial.print("SENSOR_ERROR");
    } else {
      Serial.print(temperature, 2);
    }

    Serial.print(",");
    Serial.println(count);
  }
}
