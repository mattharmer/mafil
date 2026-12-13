"""Differential-drive motor helper for the L298N on MAFIL.

On a Raspberry Pi this drives GPIO. On a desktop, or with ``MAFIL_MOCK=1``,
the same calls are logged by the mock GPIO layer.
"""

from time import sleep

from mafil_gpio import GPIO, IS_MOCK

GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)


class Motor(object):
    def __init__(self, EnaA, In1A, In2A, EnaB, In1B, In2B):
        self.EnaA = EnaA
        self.In1A = In1A
        self.In2A = In2A
        self.EnaB = EnaB
        self.In1B = In1B
        self.In2B = In2B
        GPIO.setup(self.EnaA, GPIO.OUT)
        GPIO.setup(self.In1A, GPIO.OUT)
        GPIO.setup(self.In2A, GPIO.OUT)
        GPIO.setup(self.EnaB, GPIO.OUT)
        GPIO.setup(self.In1B, GPIO.OUT)
        GPIO.setup(self.In2B, GPIO.OUT)
        self.pwmA = GPIO.PWM(self.EnaA, 100)
        self.pwmA.start(0)
        self.pwmB = GPIO.PWM(self.EnaB, 100)
        self.pwmB.start(0)

    def move(self, speed=0.5, turn=0, t=0):
        speed *= 100
        turn *= 100
        leftSpeed = speed - turn
        rightSpeed = speed + turn
        if leftSpeed > 100:
            leftSpeed = 100
        elif leftSpeed < -100:
            leftSpeed = -100
        if rightSpeed > 100:
            rightSpeed = 100
        elif rightSpeed < -100:
            rightSpeed = -100

        self.pwmA.ChangeDutyCycle(abs(leftSpeed))
        self.pwmB.ChangeDutyCycle(abs(rightSpeed))

        if leftSpeed > 0:
            GPIO.output(self.In1A, GPIO.HIGH)
            GPIO.output(self.In2A, GPIO.LOW)
        else:
            GPIO.output(self.In1A, GPIO.LOW)
            GPIO.output(self.In2A, GPIO.HIGH)

        if rightSpeed > 0:
            GPIO.output(self.In1B, GPIO.HIGH)
            GPIO.output(self.In2B, GPIO.LOW)
        else:
            GPIO.output(self.In1B, GPIO.LOW)
            GPIO.output(self.In2B, GPIO.HIGH)

        sleep(t)

    def stop(self, t=0):
        self.pwmA.ChangeDutyCycle(0)
        self.pwmB.ChangeDutyCycle(0)
        sleep(t)


def default_motor():
    # Wiring from the original Pi build: L298N ENA/IN1/IN2 and ENB/IN3/IN4.
    return Motor(13, 17, 27, 12, 22, 23)


def main():
    motor = default_motor()
    if IS_MOCK:
        print("Mock GPIO: running a short motor demo (no hardware).")
        motor.move(0.6, 0, 0.05)
        motor.stop(0.05)
        motor.move(-0.5, 0.2, 0.05)
        motor.stop(0.05)
        return
    motor.move(0.6, 0, 2)
    motor.stop(2)
    motor.move(-0.5, 0.2, 2)
    motor.stop(2)


if __name__ == "__main__":
    main()
