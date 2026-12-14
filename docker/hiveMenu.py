"""Small text-to-speech smoke script used as the Docker image default command."""

from __future__ import print_function

import os
import sys


MESSAGE = "Using Dockerfile for the first time."


def _mock():
    return os.environ.get("MAFIL_MOCK", "").strip().lower() in ("1", "true", "yes", "on")


def speak(message=MESSAGE):
    print(message)
    if _mock() and not os.environ.get("MAFIL_SPEAK"):
        return 0
    try:
        import pyttsx3
    except ImportError:
        print("pyttsx3 is not installed; printed the message instead.")
        return 0
    try:
        engine = pyttsx3.init()
        engine.say(message)
        engine.runAndWait()
    except Exception as exc:
        print("Text-to-speech failed ({}). Message was printed above.".format(exc))
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(speak())
