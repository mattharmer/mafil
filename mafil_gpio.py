"""GPIO access that works on a Raspberry Pi and in mock/desktop mode.

Import this instead of ``RPi.GPIO``. When ``RPi.GPIO`` is missing, or when
``MAFIL_MOCK=1`` is set, a logging stand-in is used so motor modules can be
imported and exercised without hardware.
"""

from __future__ import print_function

import logging
import os

logger = logging.getLogger("mafil.gpio")


def _env_flag(name):
    return os.environ.get(name, "").strip().lower() in ("1", "true", "yes", "on")


def mock_requested():
    return _env_flag("MAFIL_MOCK")


class MockPWM(object):
    def __init__(self, pin, freq):
        self.pin = pin
        self.freq = freq
        self.duty = 0
        self.running = False

    def start(self, duty):
        self.running = True
        self.ChangeDutyCycle(duty)

    def ChangeDutyCycle(self, duty):
        self.duty = duty
        logger.info("PWM pin=%s freq=%s duty=%s", self.pin, self.freq, duty)

    def stop(self):
        self.running = False
        logger.info("PWM stop pin=%s", self.pin)


class MockGPIO(object):
    BCM = "BCM"
    BOARD = "BOARD"
    OUT = "OUT"
    IN = "IN"
    HIGH = 1
    LOW = 0
    PUD_UP = "PUD_UP"
    PUD_DOWN = "PUD_DOWN"
    BOTH = "BOTH"
    RISING = "RISING"
    FALLING = "FALLING"

    def __init__(self):
        self.mode = None
        self.warnings = True
        self.pins = {}
        self.pwm = {}
        self.events = {}
        self.cleaned = False

    def setmode(self, mode):
        self.mode = mode

    def setwarnings(self, flag):
        self.warnings = bool(flag)

    def setup(self, pin, direction, pull_up_down=None):
        self.pins[pin] = {
            "direction": direction,
            "value": 0,
            "pull_up_down": pull_up_down,
        }

    def output(self, pin, value):
        self.pins.setdefault(pin, {})["value"] = 1 if value else 0
        logger.info("GPIO output pin=%s value=%s", pin, value)

    def input(self, pin):
        return self.pins.get(pin, {}).get("value", 0)

    def PWM(self, pin, freq):
        pwm = MockPWM(pin, freq)
        self.pwm[pin] = pwm
        return pwm

    def add_event_detect(self, pin, edge, callback=None, bouncetime=None):
        self.events[pin] = {"edge": edge, "callback": callback, "bouncetime": bouncetime}

    def remove_event_detect(self, pin):
        self.events.pop(pin, None)

    def simulate_edge(self, pin):
        """Fire a registered callback, for tests and desktop demos."""
        handler = self.events.get(pin, {}).get("callback")
        if handler:
            handler(pin)

    def cleanup(self, pin=None):
        self.cleaned = True
        if pin is None:
            self.pins.clear()
            self.pwm.clear()
            self.events.clear()
        else:
            self.pins.pop(pin, None)
            self.pwm.pop(pin, None)
            self.events.pop(pin, None)
        logger.info("GPIO cleanup %s", "all" if pin is None else pin)


def _load_gpio():
    if mock_requested():
        logger.info("MAFIL_MOCK=1: using mock GPIO")
        return MockGPIO(), True
    try:
        import RPi.GPIO as real_gpio  # type: ignore

        return real_gpio, False
    except ImportError:
        logger.info("RPi.GPIO not installed: using mock GPIO")
        return MockGPIO(), True


GPIO, IS_MOCK = _load_gpio()
