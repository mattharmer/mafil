#!/usr/bin/env python3
"""Small stepper sequence used on the original MAFIL chassis.

GPIO work runs only when ``run()`` is called, so the module can be imported
without hardware. ``MAFIL_MOCK=1`` logs the coil steps instead of driving pins.
"""

import time

from mafil_gpio import GPIO, IS_MOCK

delay = 0.0208
steps = 1

# Enable pins
enable_a = 1  # Purple
enable_b = 12  # Blue
coil_A_1_pin = 6  # White
coil_A_2_pin = 5  # Red
coil_B_1_pin = 26  # Orange
coil_B_2_pin = 13  # Yellow


def setup():
    GPIO.setmode(GPIO.BCM)
    GPIO.setwarnings(False)
    GPIO.setup(enable_a, GPIO.OUT)
    GPIO.setup(enable_b, GPIO.OUT)
    GPIO.setup(coil_A_1_pin, GPIO.OUT)
    GPIO.setup(coil_A_2_pin, GPIO.OUT)
    GPIO.setup(coil_B_1_pin, GPIO.OUT)
    GPIO.setup(coil_B_2_pin, GPIO.OUT)


def setStep(w1, w2, w3, w4):
    GPIO.output(coil_A_1_pin, w1)
    GPIO.output(coil_A_2_pin, w2)
    GPIO.output(coil_B_1_pin, w3)
    GPIO.output(coil_B_2_pin, w4)


def run(n_steps=None, step_delay=None):
    n_steps = steps if n_steps is None else n_steps
    step_delay = delay if step_delay is None else step_delay
    setup()
    GPIO.output(enable_a, True)
    GPIO.output(enable_b, True)

    for _i in range(0, n_steps):
        if not IS_MOCK:
            time.sleep(1)

        # Position 1 In front
        setStep(0, 1, 1, 0)
        if not IS_MOCK:
            time.sleep(step_delay)

        # Position 2 Normal
        setStep(0, 1, 0, 1)
        if not IS_MOCK:
            time.sleep(step_delay)

    GPIO.output(enable_a, False)
    GPIO.output(enable_b, False)
    if IS_MOCK:
        print("Mock GPIO: stepper sequence complete.")


if __name__ == "__main__":
    run()
