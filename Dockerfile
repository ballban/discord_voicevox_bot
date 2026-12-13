FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    DATA_PATH=/app/data/user_data.json \
    AUDIO_PATH=/app/audio

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg libopus0 \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /app/data /app/audio

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY main.py VERSION ./

ARG BOT_COMMIT_SHA=unknown
ARG BOT_BUILD_TIME=unknown
ENV BOT_COMMIT_SHA=${BOT_COMMIT_SHA} \
    BOT_BUILD_TIME=${BOT_BUILD_TIME}

CMD ["python", "main.py"]
