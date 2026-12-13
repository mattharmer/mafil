"""Drive both motors until left/right IR encoder discs reach a tick count.

GPIO setup and the wait loop run only when this file is executed as a
script, so the module can be imported in tests. Use ``MAFIL_MOCK=1`` on a
desktop.
"""

from time import sleep

from mafil_gpio import GPIO, IS_MOCK

# Define GPIO Pin Numbers
Ena = 13
In1 = 17
In2 = 27
Enb = 12
In3 = 22
In4 = 23
Lir = 16
Rir = 4

# Declare User Variables
encoderAmount = 189 * 3  # * ticks by two to count all ticks.
motorDirection = 1
motorSpeedLeft = 40
motorSpeedRight = 40

irLCount = 0
irRCount = 0
pwmEna = None
pwmEnb = None
_configured = False


def _reached_encoder_amount():
    # Original ``if (irLCount) or (irRCount) >= encoderAmount`` is always
    # true once the left counter is non-zero (operator precedence). Both
    # wheels should stop when either side hits the target.
    return irLCount >= encoderAmount or irRCount >= encoderAmount


def setup():
    """Configure pins and PWM. Safe to call more than once."""
    global pwmEna, pwmEnb, _configured, motorSpeedLeft, motorSpeedRight
    GPIO.setmode(GPIO.BCM)
    GPIO.setwarnings(False)
    GPIO.setup(Ena, GPIO.OUT)
    GPIO.setup(In1, GPIO.OUT)
    GPIO.setup(In2, GPIO.OUT)
    GPIO.setup(Enb, GPIO.OUT)
    GPIO.setup(In3, GPIO.OUT)
    GPIO.setup(In4, GPIO.OUT)
    GPIO.setup(Lir, GPIO.IN, pull_up_down=GPIO.PUD_UP)
    GPIO.setup(Rir, GPIO.IN, pull_up_down=GPIO.PUD_UP)

    pwmEna = GPIO.PWM(Ena, 100)
    pwmEnb = GPIO.PWM(Enb, 100)
    pwmEna.start(0)
    pwmEnb.start(0)
    pwmEna.ChangeDutyCycle(motorSpeedLeft)
    pwmEnb.ChangeDutyCycle(motorSpeedRight)

    # Send Move Command to Motor Controller
    GPIO.output(In1, GPIO.HIGH)
    GPIO.output(In2, GPIO.LOW)
    GPIO.output(In3, GPIO.HIGH)
    GPIO.output(In4, GPIO.LOW)

    GPIO.add_event_detect(Lir, GPIO.BOTH, callback=irLcallback)
    GPIO.add_event_detect(Rir, GPIO.BOTH, callback=irRcallback)
    _configured = True
    return pwmEna, pwmEnb


def _clamp_speeds():
    global motorSpeedLeft, motorSpeedRight
    if motorSpeedLeft > 99:
        motorSpeedLeft = 100
    if motorSpeedRight > 99:
        motorSpeedRight = 100
    if motorSpeedLeft < 1:
        motorSpeedLeft = 1
    if motorSpeedRight < 1:
        motorSpeedRight = 1


def _stop_motors():
    if pwmEna is not None:
        pwmEna.ChangeDutyCycle(0)
    if pwmEnb is not None:
        pwmEnb.ChangeDutyCycle(0)


def irLcallback(channel):
    global irLCount, irRCount, motorSpeedLeft, motorSpeedRight

    irLCount += 1
    print("Tick irL", irLCount)

    if _reached_encoder_amount():
        sleep(0.01)
        _stop_motors()
        print("Left IR reached Final Ticks", irLCount)
        print("Right IR reached Final Ticks", irRCount)
        print("CTRL-C to Kill")
        GPIO.cleanup()
        return

    print("motorSpeedLeft", motorSpeedLeft)

    if irLCount > irRCount + 4:
        motorSpeedLeft -= 0.2
        motorSpeedRight += 0.2

    _clamp_speeds()
    if pwmEna is not None:
        pwmEna.ChangeDutyCycle(motorSpeedLeft)
    if pwmEnb is not None:
        pwmEnb.ChangeDutyCycle(motorSpeedRight)


def irRcallback(channel):
    global irLCount, irRCount, motorSpeedLeft, motorSpeedRight
    irRCount += 1
    print("Tick irR", irRCount)

    if irRCount >= encoderAmount:
        sleep(0.01)
        _stop_motors()
        print("Right IR reached Final Ticks of", irRCount)
        print("CTRL-C to Kill")
        GPIO.cleanup()
        return

    print("motorSpeedRight", motorSpeedRight)

    if irRCount > irLCount + 4:
        motorSpeedLeft += 0.2
        motorSpeedRight -= 0.2

    _clamp_speeds()
    if pwmEna is not None:
        pwmEna.ChangeDutyCycle(motorSpeedLeft)
    if pwmEnb is not None:
        pwmEnb.ChangeDutyCycle(motorSpeedRight)


def reset_counts():
    global irLCount, irRCount, motorSpeedLeft, motorSpeedRight
    irLCount = 0
    irRCount = 0
    motorSpeedLeft = 40
    motorSpeedRight = 40


def run(wait_seconds=1000):
    """Start motors and wait for encoder ticks (or Ctrl-C)."""
    setup()
    if IS_MOCK:
        print(
            "Mock GPIO: no IR encoder pulses will arrive. "
            "Exiting without waiting {}s. Use tests to simulate ticks.".format(
                wait_seconds
            )
        )
        _stop_motors()
        GPIO.cleanup()
        return
    try:
        sleep(wait_seconds)
    except KeyboardInterrupt:
        _stop_motors()
        GPIO.cleanup()


if __name__ == "__main__":
    run()
