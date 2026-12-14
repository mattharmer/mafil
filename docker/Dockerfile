# Original experiment used python:3.8. The code stays 3.8-compatible;
# 3.11-slim is the image so builds keep working after 3.8 went end-of-life.
FROM python:3.11-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MAFIL_MOCK=0

RUN apt-get update && apt-get install -y --no-install-recommends \
        espeak-ng \
        espeak \
        libespeak-ng1 \
        libespeak1 \
        libportaudio2 \
        portaudio19-dev \
        libasound2 \
        alsa-utils \
        gcc \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Build from the repository root:
#   docker build -f docker/Dockerfile -t hive-menu .
COPY docker/hiveMenu.py docker/voiceMenu.py docker/ros_entrypoint.sh ./
COPY mafil_voice.py mafil_gpio.py ./

RUN pip install --no-cache-dir 'pyttsx3>=2.90' 'SpeechRecognition>=3.8.1' \
    && chmod +x ros_entrypoint.sh

# ROS 2 Foxy is optional; ros_entrypoint.sh no-ops if it is not installed.
ENTRYPOINT ["./ros_entrypoint.sh"]
CMD ["python", "./hiveMenu.py"]
