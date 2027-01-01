// Receives servo angles over USB serial and drives the servos with PWM.
//
// Line format:  S,<servo 1>,<servo 2>,...\n     e.g.  S,90,120,45,90
// Angles are whole degrees, 0..180. Servos that are not wired can be ignored.
// Board: Arduino Uno/Nano/Mega, with the standard Servo library.

#include <Servo.h>
#include <stdlib.h>

const uint8_t SERVO_PINS[] = {3, 5, 6, 9};  // joint1, joint2, joint3, joint4
const uint8_t SERVO_COUNT = sizeof(SERVO_PINS) / sizeof(SERVO_PINS[0]);

Servo servos[SERVO_COUNT];
char line[40];
uint8_t lineLength = 0;
bool lineTooLong = false;

// Moves the servos only if the whole line is valid.
void handleLine(const char *text) {
  if (text[0] != 'S') return;
  int angles[SERVO_COUNT];
  const char *cursor = text + 1;
  for (uint8_t i = 0; i < SERVO_COUNT; i++) {
    if (*cursor != ',') return;
    cursor++;
    char *end;
    long value = strtol(cursor, &end, 10);
    if (end == cursor) return;
    angles[i] = constrain(value, 0, 180);
    cursor = end;
  }
  if (*cursor != '\0') return;
  for (uint8_t i = 0; i < SERVO_COUNT; i++) servos[i].write(angles[i]);
}

void setup() {
  Serial.begin(115200);
  for (uint8_t i = 0; i < SERVO_COUNT; i++) {
    servos[i].write(90);  // start centred, which is the arm's zero pose
    servos[i].attach(SERVO_PINS[i]);
  }
}

void loop() {
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == '\n') {
      line[lineLength] = '\0';
      if (!lineTooLong) handleLine(line);
      lineLength = 0;
      lineTooLong = false;
    } else if (c == '\r') {
      // ignored, so that CR+LF line endings also work
    } else if (lineLength < sizeof(line) - 1) {
      line[lineLength++] = c;
    } else {
      lineTooLong = true;
    }
  }
}
