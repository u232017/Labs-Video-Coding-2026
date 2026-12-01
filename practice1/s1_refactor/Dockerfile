# 1. Base image with Python ready out of the box (no venv or apt-get needed)
FROM python:3.11-slim AS base

WORKDIR /app

# Copy only the static ffmpeg and ffprobe binaries
COPY --from=mwader/static-ffmpeg:latest /ffmpeg /ffprobe /usr/local/bin/

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app ./practice1/s1_refactor/app
COPY services ./practice1/s1_refactor/services

# 2. Tests stage
FROM base AS tests
RUN pip install --no-cache-dir pytest==8.3.5 httpx==0.28.1
COPY tests ./practice1/s1_refactor/tests
CMD ["pytest", "-q", "practice1/s1_refactor/tests"]

# 3. Production stage (API)
FROM base AS api
EXPOSE 8000
CMD ["uvicorn", "practice1.s1_refactor.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
