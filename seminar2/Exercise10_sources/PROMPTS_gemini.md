# Gemini Prompt Log

## User Query

> I'm running an application off of VSCode, a Fast API with two docker containers one containing the API and another one that runs ffmpeg. I want you to create an endpoint that reads a video and returns at least 5 relevant data. Use ffprobe with JSON output: codec, profile/level, bitrate, fps, pix_fmt, duration...

---

## Gemini Response

Because your FastAPI app and `ffmpeg` live in separate containers, the cleanest way to connect them is a **shared Docker volume** (for the video files) paired with a **lightweight HTTP wrapper** inside the `ffmpeg` container that executes `ffprobe` on demand.

### 1. Docker Compose Setup

Both containers mount the same `/media` volume so the API can save an uploaded video and pass just the file path to the `ffmpeg` container.

```yaml
# docker-compose.yml
services:
  api:
    build: ./api
    ports:
      - "8000:8000"
    volumes:
      - shared_media:/media
    environment:
      - FFPROBE_SERVICE_URL=http://ffmpeg-worker:8001
    depends_on:
      - ffmpeg-worker

  ffmpeg-worker:
    build: ./ffmpeg-worker
    volumes:
      - shared_media:/media

volumes:
  shared_media:
```

### 2. FFmpeg Container (`ffmpeg-worker/`)

A minimal FastAPI wrapper inside your `ffmpeg` container executes `ffprobe` and returns the raw JSON.

**`ffmpeg-worker/Dockerfile`**
```dockerfile
FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir fastapi uvicorn

WORKDIR /app
COPY worker.py .

CMD ["uvicorn", "worker:app", "--host", "0.0.0.0", "--port", "8001"]
```

**`ffmpeg-worker/worker.py`**
```python
import json
import subprocess
from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

class ProbeRequest(BaseModel):
    file_path: str

@app.post("/probe")
def probe_video(req: ProbeRequest):
    path = Path(req.file_path)
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Video file not found in shared volume.")

    cmd = [
        "ffprobe",
        "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        str(path),
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise HTTPException(status_code=422, detail=f"ffprobe failed: {result.stderr}")

    return json.loads(result.stdout)
```

### 3. Main FastAPI Endpoint (`api/main.py`)

This endpoint accepts a video upload, writes it to `/media`, calls the `ffmpeg-worker`, safely parses the `ffprobe` JSON (including fractional frame rates like `30000/1001` without using `eval`), and cleans up the temporary file.

Install `httpx` and `python-multipart` in your API container (`pip install httpx python-multipart`).

```python
import os
import shutil
import uuid
from fractions import Fraction
from pathlib import Path
from typing import Optional

import httpx
from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel

app = FastAPI()

MEDIA_DIR = Path("/media")
FFPROBE_SERVICE_URL = os.getenv("FFPROBE_SERVICE_URL", "http://ffmpeg-worker:8001")


class VideoMetadata(BaseModel):
    filename: str
    codec: Optional[str] = None
    profile: Optional[str] = None
    level: Optional[int] = None
    bitrate_bps: Optional[int] = None
    fps: Optional[float] = None
    pix_fmt: Optional[str] = None
    duration_sec: Optional[float] = None
    width: Optional[int] = None
    height: Optional[int] = None


def parse_fps(rate_str: Optional[str]) -> Optional[float]:
    if not rate_str or rate_str in ("0/0", "N/A"):
        return None
    try:
        return round(float(Fraction(rate_str)), 3)
    except (ValueError, ZeroDivisionError):
        return None


def extract_metadata(probe_data: dict, original_filename: str) -> VideoMetadata:
    streams = probe_data.get("streams", [])
    fmt = probe_data.get("format", {})

    video_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    if not video_stream:
        raise HTTPException(status_code=422, detail="No video stream found in file.")

    # Fall back to container-level bitrate/duration if stream-level values are missing
    raw_bitrate = video_stream.get("bit_rate") or fmt.get("bit_rate")
    raw_duration = video_stream.get("duration") or fmt.get("duration")
    raw_fps = video_stream.get("avg_frame_rate") or video_stream.get("r_frame_rate")

    return VideoMetadata(
        filename=original_filename,
        codec=video_stream.get("codec_name"),
        profile=video_stream.get("profile"),
        level=video_stream.get("level"),
        bitrate_bps=int(raw_bitrate) if raw_bitrate else None,
        fps=parse_fps(raw_fps),
        pix_fmt=video_stream.get("pix_fmt"),
        duration_sec=round(float(raw_duration), 3) if raw_duration else None,
        width=video_stream.get("width"),
        height=video_stream.get("height"),
    )


@app.post("/video/metadata", response_model=VideoMetadata)
async def get_video_metadata(file: UploadFile = File(...)):
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    suffix = Path(file.filename or "").suffix
    temp_path = MEDIA_DIR / f"{uuid.uuid4().hex}{suffix}"

    try:
        with temp_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{FFPROBE_SERVICE_URL}/probe",
                json={"file_path": str(temp_path)},
            )

        if response.status_code != 200:
            raise HTTPException(
                status_code=response.status_code,
                detail=response.json().get("detail", "Error probing video"),
            )

        return extract_metadata(response.json(), file.filename or temp_path.name)

    except httpx.RequestError as exc:
        raise HTTPException(status_code=503, detail=f"FFmpeg worker unreachable: {exc}")
    finally:
        if temp_path.exists():
            temp_path.unlink()
```

### 4. Example Response

Testing with `curl -X POST "http://localhost:8000/video/metadata" -F "file=@sample.mp4"` returns:

```json
{
  "filename": "sample.mp4",
  "codec": "h264",
  "profile": "High",
  "level": 40,
  "bitrate_bps": 4512890,
  "fps": 29.97,
  "pix_fmt": "yuv420p",
  "duration_sec": 12.54,
  "width": 1920,
  "height": 1080
}
```