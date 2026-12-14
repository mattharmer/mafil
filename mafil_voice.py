"""Spoken (or typed) voice menu for MAFIL.

Command phrases and replies match Matt Harmer's original voice menu. The
loop can use a microphone or stdin (``--text`` / ``MAFIL_MOCK=1``). Host
shutdown is a no-op unless ``MAFIL_ALLOW_SHUTDOWN=1`` is set.
"""

from __future__ import print_function

import argparse
import logging
import os
import subprocess
import sys

logger = logging.getLogger("mafil.voice")

BOOT_MESSAGE = "Hello. How can I assist?"

WHO_MESSAGES = (
    "My acronym is Movement Autonomos Feedback Image Learning",
    "I am a prototype Artificial Intelligence that learns and provides feedback",
)

WHAT_MESSAGES = (
    "I can be controlled using a keyboard",
    "My ears are a mic that listens to things",
    "A speaker is used for my mouth",
    "I have eyes for detecting objects so I know what I am looking at",
    "My wheels encode their position which means I know where I am",
    "I am getting sonar for touching walls and objects",
    "Then I will move by myself",
    "see things",
    "respond",
    "and learn",
)

SYSTEM_CHECK_MESSAGES = (
    "System Check",
    "Checking Motors one rotation in each direction",
)

DRIVE_MESSAGES = ("Drive Mode",)

SHUTDOWN_MESSAGES = ("System Powering down in 1 minute",)

# Original script printed msgBest2 without defining it (NameError).
MOVE_FORWARD_MESSAGES = (
    "Moving forward one meter",
    "Encoder count started",
)

UNKNOWN_MESSAGES = (
    "Unable to recognize what you said",
    "Continuing ",
)


def _env_flag(name):
    return os.environ.get(name, "").strip().lower() in ("1", "true", "yes", "on")


def shutdown_allowed():
    return _env_flag("MAFIL_ALLOW_SHUTDOWN")


def mock_mode():
    return _env_flag("MAFIL_MOCK")


def classify(utterance):
    """Return a command name for a recognised phrase."""
    ch = (utterance or "").lower()
    if not ch.strip():
        return "unknown"

    # Original had ``("run" in ch) or ("load")`` which is always true because
    # a non-empty string is truthy. Require the word in the phrase instead.
    if (("system" in ch) or ("check" in ch)) and (("run" in ch) or ("load" in ch)):
        return "system_check"
    if ("drive" in ch) or ("mode" in ch):
        return "drive"
    # Original matched ``("shut" in ch) or ("down" in ch)``, which is too
    # broad (any "down"). Keep the shutdown intent: shut + down, or "shutdown".
    if "shutdown" in ch or (("shut" in ch) and ("down" in ch)):
        return "shutdown"
    if ("who" in ch) and ("you" in ch):
        return "who"
    if ("what" in ch) and ("can" in ch):
        return "what"
    if ("move" in ch) and ("forward" in ch):
        return "move_forward"
    return "unknown"


def messages_for(command):
    return {
        "system_check": SYSTEM_CHECK_MESSAGES,
        "drive": DRIVE_MESSAGES,
        "shutdown": SHUTDOWN_MESSAGES,
        "who": WHO_MESSAGES,
        "what": WHAT_MESSAGES,
        "move_forward": MOVE_FORWARD_MESSAGES,
        "unknown": UNKNOWN_MESSAGES,
    }.get(command, UNKNOWN_MESSAGES)


def handle_command(utterance):
    """Classify a phrase and return ``(command, messages)``."""
    command = classify(utterance)
    return command, messages_for(command)


def pick_voice_id(voices, preferred_index=0):
    if not voices:
        return None
    index = preferred_index if preferred_index < len(voices) else 0
    return voices[index].id


def _init_engine(rate=180, voice_index=0):
    try:
        import pyttsx3
    except ImportError:
        logger.warning("pyttsx3 is not installed; speaking to stdout")
        return None
    try:
        engine = pyttsx3.init()
    except Exception as exc:
        logger.warning("Could not start text-to-speech (%s); speaking to stdout", exc)
        return None
    try:
        engine.setProperty("rate", rate)
        engine.setProperty("volume", 1)
        voices = engine.getProperty("voices") or []
        voice_id = pick_voice_id(voices, voice_index)
        if voice_id:
            engine.setProperty("voice", voice_id)
    except Exception as exc:
        logger.warning("Could not configure text-to-speech: %s", exc)
    return engine


def speak(message, engine=None, rate=140, voice_index=0):
    """Speak ``message``, or print it when TTS / audio is unavailable."""
    print(message)
    if mock_mode() and not _env_flag("MAFIL_SPEAK"):
        return
    own_engine = engine is None
    if engine is None:
        engine = _init_engine(rate=rate, voice_index=voice_index)
    if engine is None:
        return
    try:
        engine.say("{}".format(message))
        engine.runAndWait()
    except Exception as exc:
        logger.warning("TTS failed: %s", exc)
    finally:
        if own_engine:
            try:
                engine.stop()
            except Exception:
                pass


def maybe_shutdown():
    """Run the host ``shutdown`` command only when explicitly enabled."""
    if shutdown_allowed():
        print("MAFIL_ALLOW_SHUTDOWN=1: running host shutdown")
        subprocess.run(["shutdown"])
        return True
    print(
        "Shutdown command ignored (safe default). "
        "Set MAFIL_ALLOW_SHUTDOWN=1 to allow the host shutdown command."
    )
    return False


def listen_microphone(recognizer):
    import speech_recognition as sr

    with sr.Microphone() as source:
        print("Start speaking I am listening")
        audio = recognizer.listen(source)
        print("Done listening")
    return recognizer.recognize_google(audio, language="en-GB")


def listen_text():
    try:
        line = input("You: ")
    except EOFError:
        return None
    return line


def get_utterance(recognizer, text_mode):
    if text_mode or mock_mode():
        return listen_text()
    try:
        import speech_recognition as sr  # noqa: F401
    except ImportError:
        print("speech_recognition is not installed; falling back to typed input")
        return listen_text()
    try:
        return listen_microphone(recognizer)
    except Exception as exc:
        print("Could not recognise speech ({}). Try --text or MAFIL_MOCK=1.".format(exc))
        return ""


def run_menu(text_mode=False, once=False, allow_shutdown=False):
    if allow_shutdown:
        os.environ["MAFIL_ALLOW_SHUTDOWN"] = "1"

    recognizer = None
    if not (text_mode or mock_mode()):
        try:
            import speech_recognition as sr

            recognizer = sr.Recognizer()
        except ImportError:
            recognizer = None
            text_mode = True

    while True:
        if sys.stdout.isatty():
            os.system("cls" if os.name == "nt" else "clear")

        speak(BOOT_MESSAGE, rate=180, voice_index=0)
        utterance = get_utterance(recognizer, text_mode)
        if utterance is None:
            break

        command, messages = handle_command(utterance)
        voice_index = 0 if command in ("unknown",) else 3
        for message in messages:
            speak(message, rate=140, voice_index=voice_index)

        if command == "shutdown":
            maybe_shutdown()

        if once:
            return command

    return None


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="MAFIL spoken (or typed) voice menu"
    )
    parser.add_argument(
        "--text",
        action="store_true",
        help="Read commands from stdin instead of the microphone",
    )
    parser.add_argument(
        "--once",
        action="store_true",
        help="Handle a single command and exit",
    )
    parser.add_argument(
        "--allow-shutdown",
        action="store_true",
        help="Allow the shutdown voice command to run the host shutdown",
    )
    parser.add_argument(
        "--mock",
        action="store_true",
        help="Desktop/sim mode: typed input, no TTS unless MAFIL_SPEAK=1",
    )
    return parser.parse_args(argv)


def main(argv=None):
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    args = parse_args(argv)
    if args.mock:
        os.environ["MAFIL_MOCK"] = "1"
    try:
        run_menu(
            text_mode=args.text or args.mock,
            once=args.once,
            allow_shutdown=args.allow_shutdown,
        )
    except KeyboardInterrupt:
        print("\nVoice menu stopped.")
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
