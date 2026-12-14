# MAFIL

**MAFIL** (Movement Autonomous Feedback Image Learning) is a small robot-car build: a Raspberry Pi, motors and sensors, a camera, and on-device object detection, plus a spoken voice menu.

**Matt Harmer** · Lake Macquarie, NSW · [LinkedIn](https://www.linkedin.com/in/matt-harmer-me/) · [GitHub](https://github.com/mattharmer/mafil)

Python 3.8+ (desktop mock mode or Raspberry Pi OS). MIT licensed — see `LICENSE`.

---

## Problem

I wanted a vehicle that could move under program control, notice something in front of it, and change what it did next — stop, record, or start a simple audio menu if a person was detected — rather than only being driven by a remote.

## What I built

On a Raspberry Pi (the build notes are for Raspberry Pi OS), I wrote modular Python for:

- Motor and encoder control, including travel over a set encoder count
- A sonar-triggered pause in the path so the camera can look at an object
- TensorFlow Lite object detection with the EfficientDet-Lite0 model, and a path for a Coral Edge TPU model if the accelerator is attached
- Recording while a person is in view, and a short audio menu when a known person is detected
- Supporting modules for audio play/record, a stepper, and saving images

A Fritzing schematic, a parts list, written wiring notes, and a Blender model of the robot are in `hardware/`.

![Blender model of the MAFIL chassis](images/mafil-blender-model.png)

*Blender model of the MAFIL chassis*

There is also an early Python voice-assistant experiment in `assistant/`. It follows published tutorials (linked in that folder's README) and is not the main robot codebase. Run it with a local `.env` file; a template is in `assistant/.env.example`. **Do not commit a real `.env`.**

---

## Hardware

From `hardware/Mafil_Components.ods` and the original wiring:

| Area | Parts |
| --- | --- |
| Computer | Raspberry Pi 4 Model B, 32 GB microSD (optional SSD) |
| Vision | 5 MP 1080p OV5647 camera |
| Range | HC-SR04 ultrasonic sensor |
| Drive | L298N dual H-bridge, four TT geared DC motors, 20-hole encoder discs, IR speed sensors on GPIO 16 and 4 |
| Motor GPIO | ENA 13, IN1 17, IN2 27, ENB 12, IN3 22, IN4 23 |
| Audio | MAX98357 I2S amp, HP single speaker, USB microphone for the voice menu |
| Power | 14.8 V 4S Li-poly, LM2596 step-down converters |
| Other | 12 V brushless fan, 3D-printed chassis, mixed wiring |

Schematic: `hardware/mafil_schematic.fzz`. Build notes: `hardware/Mafil_Build.odt`.

---

## Setup

```bash
git clone https://github.com/mattharmer/mafil.git
cd mafil
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install -r requirements-dev.txt   # pytest, for the smoke tests
```

### Raspberry Pi (live hardware)

On Raspberry Pi OS, also install the Pi-only packages:

```bash
sudo apt-get update
sudo apt-get install -y python3-pyaudio espeak-ng portaudio19-dev
pip install RPi.GPIO picamera tflite-runtime tflite-support pygame PyAudio
```

Coral Edge TPU is optional: use `efficientdet_lite0_edgetpu.tflite` with `--enableEdgeTPU`.

Run a motor check, encoder travel, or the detector:

```bash
python moduleMotor.py
python moduleEncoderMotor.py
python mafilDetectTFlite.py --model efficientdet_lite0.tflite
python mafilMenuPerson.py --text          # typed commands if you have no mic
python mafil_voice.py                    # spoken menu (microphone)
```

`mafilMain.py` prints the intended pipeline (movement → sonar pause → detect → person menu).

### Desktop (mock / sim mode)

You do not need a Pi, GPIO, camera, or speaker. Mock mode logs motor and camera calls instead of driving hardware.

```bash
export MAFIL_MOCK=1
python mafilMain.py --mock
python moduleMotor.py
python mafil_voice.py --text --once
```

Type `who are you`, `what can you do`, `move forward`, `run system check`, `drive mode`, or `shut down`.

The **shutdown** voice command does **not** halt the machine unless you opt in:

```bash
export MAFIL_ALLOW_SHUTDOWN=1    # only on a robot you are happy to power off
```

Capture path for stills (no machine-specific home directory): `MAFIL_IMAGE_PATH`, default `assets/picture.jpg`.

---

## Docker

The `docker/` folder packages the voice-menu experiment (Python + espeak for `pyttsx3`, plus libraries for `speech_recognition`). Build from the **repository root**:

```bash
docker build -f docker/Dockerfile -t hive-menu .
docker run --rm -e MAFIL_MOCK=1 hive-menu
```

That runs `hiveMenu.py` (a short TTS smoke line). For the spoken/typed menu:

```bash
docker run --rm -it -e MAFIL_MOCK=1 hive-menu python voiceMenu.py --text --once
```

On a machine with a speaker/mic, drop `MAFIL_MOCK` and pass the host sound device, for example `--device /dev/snd`. `ros_entrypoint.sh` sources ROS 2 Foxy when `/opt/ros/foxy/setup.bash` exists; this image does not install ROS, so the entrypoint is a no-op.

---

## How to test

```bash
export MAFIL_MOCK=1
pytest -q
```

GitHub Actions runs the same pytest matrix (Python 3.8 on Ubuntu 22.04, plus 3.11 and 3.12) and builds the Docker image. Tests import the motor/audio/camera modules with GPIO mocked, check voice-menu commands (including the old undefined `msgBest2` reply), and assert shutdown is a no-op by default.

Live camera, motors, sonar, Edge TPU, and microphone recognition are **not** exercised in CI.

---

## Project structure

| Path | What's there |
| --- | --- |
| `mafilMain.py` | Runbook / mock-friendly launcher |
| `mafil_voice.py` | Shared voice-menu commands (typed or spoken) |
| `mafilMenuPerson.py` | Person-detected menu (uses `mafil_voice`) |
| `mafilDetectTFlite.py` | Live TFLite detector from the camera |
| `mafil_gpio.py` | `RPi.GPIO` wrapper with desktop mock |
| `module*.py` | Motors, encoders, stepper, audio, stills, detector, drawing |
| `x_mafilDetectRecordOpenCV.py` | Haar-cascade record-while-detected experiment |
| `efficientdet_lite0.tflite` | Object-detection model used on the Pi |
| `efficientdet_lite0_edgetpu.tflite` | Edge TPU variant, if a Coral accelerator is attached |
| `hardware/` | Blender model, Fritzing schematic, parts list and build notes |
| `images/` | Blender viewport render of the chassis |
| `docker/` | Dockerfile, `hiveMenu.py`, `voiceMenu.py`, optional ROS entrypoint |
| `tests/` | pytest smoke checks with hardware mocked |
| `assistant/` | Early voice-assistant experiment (environment variables only; no secrets in the repo) |

I do not have photographs of the built robot to hand. The Blender model is the visual record of the chassis for now.

## What this shows

- I will take a system made of parts — motors, sensors, a camera, a model — and keep going until the pieces talk to each other
- I document wiring, modules and how to run the stack, not only the happy-path demo
- For a client-manager role, this is practical curiosity: when something in the loop is wrong, I want to understand why, and I will leave a record someone else can follow

## Licence

MIT. See `LICENSE`.
