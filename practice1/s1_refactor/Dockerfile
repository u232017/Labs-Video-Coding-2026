FROM python:3.13-slim-bookworm AS base

RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /workspace
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt /tmp/practice1-requirements.txt
RUN pip install --no-cache-dir -r /tmp/practice1-requirements.txt
COPY app ./practice1/s1_refactor/app
COPY services ./practice1/s1_refactor/services

FROM base AS tests
RUN pip install --no-cache-dir pytest==8.3.5 httpx==0.28.1
COPY tests ./practice1/s1_refactor/tests
CMD ["python", "-m", "pytest", "-q", "-p", "no:cacheprovider", "practice1/s1_refactor/tests"]

FROM base AS api
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "practice1.s1_refactor.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
