/**
 *  A test program for verifying the driver and motors, 
 *  without a Raspberry Pi 5 board in the circuit. 
 * 
 *  It was uploaded via PlatformIO to an Arduino Nano, 
 *  using the new bootloader (nanoatmega328new).
 */

#include "Arduino.h"

// motor A
const int PWMA = 9;
const int AIN1 = 5;
const int AIN2 = 4;

// motor B
const int PWMB = 10;
const int BIN1 = 7;
const int BIN2 = 8;

const int STBY = 6;
const int speed = 150; 

void moveForward() {
  digitalWrite(AIN1, HIGH);
  digitalWrite(AIN2, LOW);
  analogWrite(PWMA, speed);
  
  digitalWrite(BIN1, HIGH);
  digitalWrite(BIN2, LOW);
  analogWrite(PWMB, speed);
}

void moveBackward() {
  digitalWrite(AIN1, LOW);
  digitalWrite(AIN2, HIGH);
  analogWrite(PWMA, speed);
  
  digitalWrite(BIN1, LOW);
  digitalWrite(BIN2, HIGH);
  analogWrite(PWMB, speed);
}

void turnLeft() {
  digitalWrite(AIN1, LOW);
  digitalWrite(AIN2, HIGH);
  analogWrite(PWMA, speed);
  
  digitalWrite(BIN1, HIGH);
  digitalWrite(BIN2, LOW);
  analogWrite(PWMB, speed);
}

void turnRight() {
  digitalWrite(AIN1, HIGH);
  digitalWrite(AIN2, LOW);
  analogWrite(PWMA, speed);
  
  digitalWrite(BIN1, LOW);
  digitalWrite(BIN2, HIGH);
  analogWrite(PWMB, speed);
}

void stopMotors() {
  analogWrite(PWMA, 0);
  analogWrite(PWMB, 0);
  
  digitalWrite(AIN1, LOW);
  digitalWrite(AIN2, LOW);
  digitalWrite(BIN1, LOW);
  digitalWrite(BIN2, LOW);
}

void setup() {
  pinMode(PWMA, OUTPUT);
  pinMode(AIN1, OUTPUT);
  pinMode(AIN2, OUTPUT);
  pinMode(PWMB, OUTPUT);
  pinMode(BIN1, OUTPUT);
  pinMode(BIN2, OUTPUT);
  pinMode(STBY, OUTPUT);

  digitalWrite(STBY, HIGH);
  
  delay(500); 
}

void loop() {
  moveForward();
  delay(2000);
  
  stopMotors();
  delay(1000);

  moveBackward();
  delay(2000);
  
  stopMotors();
  delay(1000);

  turnLeft();
  delay(1500);
  
  turnRight();
  delay(1500);
  
  stopMotors();
  delay(3000);
}