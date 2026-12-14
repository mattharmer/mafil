# https://cdn-learn.adafruit.com/downloads/pdf/adafruit-max98357-i2s-class-d-mono-amp.pdf

import os

# freq = 44100 # audio CD quality
# bitsize = -16 # unsigned 16 bit
channels = 1  # 1 is mono, 2 is stereo
# buffer = 2048 # number of samples (experiment to get right sound)

BOOT_AUDIO = os.environ.get("MAFIL_BOOT_AUDIO", "systemBoot.mp3")


def _mock():
    return os.environ.get("MAFIL_MOCK", "").strip().lower() in ("1", "true", "yes", "on")


def play_boot(path=None, volume=0.7):
    """Play the boot clip. No-ops in mock mode or when pygame/audio is missing."""
    path = path or BOOT_AUDIO
    if _mock():
        print("[mock] play {}".format(path))
        return False
    try:
        from pygame import mixer
    except ImportError:
        print("pygame is not installed; skipping audio playback of {}".format(path))
        return False
    if not os.path.exists(path):
        print("Audio file not found: {}".format(path))
        return False
    # Original called mixer.init(channels), which set frequency=1. Use the keyword.
    mixer.init(channels=channels)
    mixer.music.load(path)
    mixer.music.set_volume(volume)
    mixer.music.play()
    return True


if __name__ == "__main__":
    play_boot()
