FROM python:3.12-slim

WORKDIR /app

# Install FFmpeg
RUN apt-get update && \
    apt-get install -y ffmpeg && \
    rm -rf /var/lib/apt/lists/*

# Install dependencies
RUN pip install --no-cache-dir fastapi uvicorn

COPY ffmpeg_server.py .

EXPOSE 8001

CMD ["uvicorn", "ffmpeg_server:app", "--host", "0.0.0.0", "--port", "8001"]