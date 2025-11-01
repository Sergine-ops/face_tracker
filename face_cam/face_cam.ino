#include <Stepper.h>
const int stepsPerRevolution = 2048; // For 28BYJ-48 stepper
Stepper myStepper(stepsPerRevolution, 8, 10, 9, 11);
char direction = 'S';
unsigned long lastStepTime = 0;
void setup() {
  Serial.begin(9600);
  myStepper.setSpeed(10); // RPM
}
void loop() {
  if (Serial.available()) {
    direction = Serial.read();
  }
  if (direction == 'L') {
    myStepper.step(-10); // rotate left continuously
  }
  else if (direction == 'R') {
    myStepper.step(10); // rotate right continuously
  }
  else {
    // 'S' — stop
    delay(10);
  }
}