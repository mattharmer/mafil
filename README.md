# MAFIL

**MAFIL** (Movement Autonomous Feedback Image Learning) is a small robot-car build: a Raspberry Pi, motors and sensors, a camera, and on-device object detection.

**Matt Harmer** · Lake Macquarie, NSW · [LinkedIn](https://www.linkedin.com/in/matt-harmer-me/) · [GitHub](https://github.com/mattharmer/mafil)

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

## What's in this repository

| Path | What's there |
| --- | --- |
| `mafilMain.py` and `module*.py` | Robot workspace: movement, detection, audio, motors |
| `efficientdet_lite0.tflite` | Object-detection model used on the Pi |
| `efficientdet_lite0_edgetpu.tflite` | Edge TPU variant, if a Coral accelerator is attached |
| `hardware/` | Blender model, Fritzing schematic, parts list and build notes |
| `images/` | Blender viewport render of the chassis |
| `assistant/` | Early voice-assistant experiment (environment variables only; no secrets in the repo) |
| `docker/` | Dockerfile, voice menu scripts and ROS 2 Foxy entrypoint for the Docker-packaged voice menu |

I do not have photographs of the built robot to hand. The Blender model is the visual record of the chassis for now.

## What this shows

- I will take a system made of parts — motors, sensors, a camera, a model — and keep going until the pieces talk to each other
- I document wiring, modules and how to run the stack, not only the happy-path demo
- For a client-manager role, this is practical curiosity: when something in the loop is wrong, I want to understand why, and I will leave a record someone else can follow

## Docker voice menu

The `docker/` folder holds my Docker packaging of the MAFIL voice menu:

- `Dockerfile`: a Python 3.8 image that installs `pyttsx3` (offline text-to-speech) and runs `hiveMenu.py`
- `hiveMenu.py`: the small text-to-speech script the image runs
- `voiceMenu.py`: the spoken menu, which listens through the microphone with `speech_recognition` and answers with `pyttsx3`
- `ros_entrypoint.sh`: a container entrypoint that loads the ROS 2 Foxy environment before running a command

Build and run the container from the repository root:

```bash
docker build -t hive-menu docker/
docker run -it hive-menu
```

`pyttsx3` speaks through the espeak library. If the container reports that `libespeak` cannot be opened, install espeak in the image, for example by adding `RUN apt-get update && apt-get install -y espeak` to the Dockerfile. Hearing the speech also needs the host's audio device passed into the container, and `voiceMenu.py` needs microphone access.

## Licence

MIT. See `LICENSE`.
