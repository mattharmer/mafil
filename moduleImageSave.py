#!/usr/bin/env python
# Camera used on the original build: 5MP 1080p OV5647 (Raspberry Pi Camera).

import os
from time import sleep

try:
    from pathlib import Path
except ImportError:  # pragma: no cover
    Path = None


def _mock():
    return os.environ.get("MAFIL_MOCK", "").strip().lower() in ("1", "true", "yes", "on")


def default_image_path():
    """Save under the current workspace, not a hard-coded /home/pi path."""
    configured = os.environ.get("MAFIL_IMAGE_PATH")
    if configured:
        return configured
    return os.path.join(os.getcwd(), "assets", "picture.jpg")


def capture_image(path=None, preview_seconds=5):
    """Capture a still. Uses PiCamera on a Pi, OpenCV as fallback, mock otherwise."""
    path = path or default_image_path()
    directory = os.path.dirname(path)
    if directory and not os.path.isdir(directory):
        os.makedirs(directory)

    if _mock():
        print("[mock] would capture still to {}".format(path))
        return path

    try:
        from picamera import PiCamera
    except ImportError:
        PiCamera = None

    if PiCamera is not None:
        camera = PiCamera()
        camera.start_preview()
        sleep(preview_seconds)
        # This should save as name of Object Detected, with an increment
        # value so no save over files.
        camera.capture(path)
        camera.stop_preview()
        camera.close()
        return path

    try:
        import cv2
    except ImportError:
        print(
            "No camera library (picamera / OpenCV). "
            "Set MAFIL_MOCK=1 or install a camera module. Path would be {}".format(path)
        )
        return None

    cap = cv2.VideoCapture(0)
    ok, frame = cap.read()
    cap.release()
    if not ok:
        print("Unable to read from camera")
        return None
    cv2.imwrite(path, frame)
    return path


if __name__ == "__main__":
    capture_image()
