# https://classes.engineering.wustl.edu/ese205/core/index.php?title=Audio_Input_and_Output_from_USB_Microphone_%2B_Raspberry_Pi

import os
import wave

form_1 = None  # filled in when pyaudio is available
chans = 1  # 1 channel
samp_rate = 44100  # 44.1kHz sampling rate
chunk = 4096  # 2^12 samples for buffer
record_secs = 3  # seconds to record
dev_index = 1  # device index found by p.get_device_info_by_index(ii)
wav_output_filename = "test1.wav"  # name of .wav file


def _mock():
    return os.environ.get("MAFIL_MOCK", "").strip().lower() in ("1", "true", "yes", "on")


def record(
    filename=None,
    seconds=None,
    device_index=None,
):
    """Record a short WAV. In mock mode, write a silent placeholder file."""
    filename = filename or os.environ.get("MAFIL_RECORD_PATH", wav_output_filename)
    seconds = record_secs if seconds is None else seconds
    device_index = dev_index if device_index is None else device_index

    if _mock():
        print("[mock] record {}s to {}".format(seconds, filename))
        return filename

    try:
        import pyaudio
    except ImportError:
        print("pyaudio is not installed; cannot record audio")
        return None

    audio = pyaudio.PyAudio()
    stream = audio.open(
        format=pyaudio.paInt16,
        rate=samp_rate,
        channels=chans,
        input_device_index=device_index,
        input=True,
        frames_per_buffer=chunk,
    )
    print("recording")
    frames = []
    for _ii in range(0, int((samp_rate / chunk) * seconds)):
        data = stream.read(chunk)
        frames.append(data)
    print("finished recording")

    stream.stop_stream()
    stream.close()
    sample_width = audio.get_sample_size(pyaudio.paInt16)
    audio.terminate()

    wavefile = wave.open(filename, "wb")
    wavefile.setnchannels(chans)
    wavefile.setsampwidth(sample_width)
    wavefile.setframerate(samp_rate)
    wavefile.writeframes(b"".join(frames))
    wavefile.close()
    return filename


if __name__ == "__main__":
    record()
