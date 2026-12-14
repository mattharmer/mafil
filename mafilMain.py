"""MAFIL robot workspace entry point.

Original intended sequence (kept as the runbook):

1. Start path movement
2. Start sonar detection
3. If sonar detects, pause path movement for object detection
4. Run mafilDetectTFlite.py  (optional ``--model``)
5. Unknown object: stop path movement and record video for later training
6. Unknown person: call mafilMenuPerson.py
7. Known person: go to audio detect / a menu for that object

This file is a safe launcher. On a desktop, ``--mock`` prints the pipeline
and exercises the motor helper against mock GPIO. On a Pi, run the modules
listed in the README for live hardware.
"""

from __future__ import print_function

import argparse
import os
import sys


PIPELINE = """MAFIL runbook
-------------
1. Start path movement (moduleMotor / moduleEncoderMotor)
2. Start sonar detection (HC-SR04; wiring in hardware/)
3. If sonar detects, pause path movement for object detection
4. Start mafilDetectTFlite.py [--model efficientdet_lite0.tflite]
5. If unknown object: stop AND camera takes video for later training
6. If unknown person: call mafilMenuPerson.py
7. If known person detected: audio detect / object-specific menu
"""


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="MAFIL robot workspace")
    parser.add_argument(
        "--mock",
        action="store_true",
        help="Desktop/sim mode: no GPIO, camera, or TTS hardware",
    )
    parser.add_argument(
        "--motor-demo",
        action="store_true",
        help="Run a short Motor.move/stop cycle (mock GPIO when --mock)",
    )
    return parser.parse_args(argv)


def motor_demo():
    from moduleMotor import IS_MOCK, default_motor

    motor = default_motor()
    duration = 0.05 if IS_MOCK else 2
    motor.move(0.6, 0, duration)
    motor.stop(duration)
    motor.move(-0.5, 0.2, duration)
    motor.stop(duration)
    print("Motor demo finished (mock={}).".format(IS_MOCK))


def main(argv=None):
    args = parse_args(argv)
    if args.mock:
        os.environ["MAFIL_MOCK"] = "1"
    print(PIPELINE)
    if args.mock:
        print("Mock mode: hardware calls are logged, not sent to GPIO/camera.")
    if args.motor_demo or args.mock:
        motor_demo()
        return 0
    print(
        "On a Raspberry Pi, run moduleMotor.py, moduleEncoderMotor.py, "
        "or mafilDetectTFlite.py. Use --mock on a desktop."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
