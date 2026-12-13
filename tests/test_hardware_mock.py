import os

import pytest

os.environ.setdefault("MAFIL_MOCK", "1")

from mafil_gpio import GPIO, IS_MOCK, MockGPIO  # noqa: E402
import moduleAudioPlay  # noqa: E402
import moduleAudioRecord  # noqa: E402
import moduleEncoderMotor  # noqa: E402
import moduleImageSave  # noqa: E402
import moduleMotor  # noqa: E402
import moduleStepperMotor  # noqa: E402


def test_gpio_is_mock():
    assert IS_MOCK is True
    assert isinstance(GPIO, MockGPIO)


def test_motor_move_and_stop():
    motor = moduleMotor.default_motor()
    motor.move(0.6, 0, 0)
    motor.stop(0)
    assert motor.pwmA.duty == 0
    assert motor.pwmB.duty == 0
    motor.move(-0.5, 0.2, 0)
    assert GPIO.pins[13]["direction"] == GPIO.OUT


def test_encoder_operator_and_ticks():
    original_amount = moduleEncoderMotor.encoderAmount
    moduleEncoderMotor.reset_counts()
    moduleEncoderMotor.encoderAmount = 5
    try:
        moduleEncoderMotor.setup()
        for _ in range(5):
            GPIO.simulate_edge(moduleEncoderMotor.Lir)
        assert moduleEncoderMotor.irLCount == 5
        assert moduleEncoderMotor._reached_encoder_amount()
    finally:
        moduleEncoderMotor.encoderAmount = original_amount
        moduleEncoderMotor.reset_counts()


def test_stepper_runs_without_hardware():
    moduleStepperMotor.run(n_steps=1, step_delay=0)
    assert GPIO.pins[moduleStepperMotor.coil_A_1_pin]["value"] in (0, 1)


def test_image_path_is_not_home_pi():
    path = moduleImageSave.default_image_path()
    assert "/home/pi/" not in path
    captured = moduleImageSave.capture_image()
    assert captured == path


def test_audio_play_and_record_mock(tmp_path, monkeypatch):
    monkeypatch.setenv("MAFIL_MOCK", "1")
    assert moduleAudioPlay.play_boot("missing.mp3") is False
    filename = str(tmp_path / "clip.wav")
    assert moduleAudioRecord.record(filename=filename, seconds=0.01) == filename


def test_encoder_run_does_not_sleep_long():
    moduleEncoderMotor.reset_counts()
    moduleEncoderMotor.run(wait_seconds=1000)
