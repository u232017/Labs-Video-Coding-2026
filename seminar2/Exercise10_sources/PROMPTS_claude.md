# PROMPTS_claude

## Prompt

> I'm running an application off of VSCode, a Fast API  with two docker containers one containing the API and another one that runs ffmpeg. I want you to create an endpoint that reads a video and returns at least 5 relevant data. Use ffprobe with JSON output: codec, profile/level, bitrate, fps, pix_fmt, duration...

## Response

I created the endpoint and a compose file. Since `ffprobe` lives in the *other* container, the API calls it there via `docker exec`, and both containers share a volume so the video is visible to both.

### `main.py`

```python
import json
import os
import shutil
import uuid
from fractions import Fraction
from pathlib import Path

import docker
from fastapi import FastAPI, File, HTTPException, UploadFile

MEDIA_DIR = Path(os.getenv("MEDIA_DIR", "/media"))        # shared volume
FFMPEG_CONTAINER = os.getenv("FFMPEG_CONTAINER", "ffmpeg")  # container name

MEDIA_DIR.mkdir(parents=True, exist_ok=True)
app = FastAPI(title="Video probe API")


def _to_float(value) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _to_int(value) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _parse_fps(rate: str | None) -> float | None:
    """ffprobe returns frame rates as fractions, e.g. '30000/1001'."""
    if not rate or rate == "0/0":
        return None
    try:
        return round(float(Fraction(rate)), 3)
    except (ValueError, ZeroDivisionError):
        return None


def run_ffprobe(path_in_container: str) -> dict:
    """Run ffprobe inside the ffmpeg container and return parsed JSON."""
    cmd = [
        "ffprobe",
        "-v", "error",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        path_in_container,
    ]
    try:
        client = docker.from_env()
        container = client.containers.get(FFMPEG_CONTAINER)
        exit_code, (stdout, stderr) = container.exec_run(cmd, demux=True)
    except docker.errors.NotFound:
        raise HTTPException(503, f"Container '{FFMPEG_CONTAINER}' not found")
    except docker.errors.DockerException as e:
        raise HTTPException(503, f"Docker error: {e}")

    if exit_code != 0:
        msg = (stderr or b"").decode(errors="replace").strip()
        raise HTTPException(422, f"ffprobe failed: {msg or 'unreadable file'}")

    return json.loads((stdout or b"{}").decode())


def summarize(probe: dict) -> dict:
    fmt = probe.get("format", {})
    streams = probe.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)

    if video is None:
        raise HTTPException(422, "No video stream found in file")

    return {
        "container": {
            "format": fmt.get("format_name"),
            "duration_s": _to_float(fmt.get("duration")),
            "size_bytes": _to_int(fmt.get("size")),
            "bitrate_bps": _to_int(fmt.get("bit_rate")),
        },
        "video": {
            "codec": video.get("codec_name"),
            "profile": video.get("profile"),
            "level": video.get("level"),  # raw value, e.g. 41 = H.264 level 4.1
            "pix_fmt": video.get("pix_fmt"),
            "width": video.get("width"),
            "height": video.get("height"),
            "fps": _parse_fps(video.get("avg_frame_rate")),
            "bitrate_bps": _to_int(video.get("bit_rate")),
            "nb_frames": _to_int(video.get("nb_frames")),
            "color_space": video.get("color_space"),
            "rotation": next(
                (sd.get("rotation") for sd in video.get("side_data_list", [])
                 if "rotation" in sd),
                None,
            ),
        },
        "audio": None if audio is None else {
            "codec": audio.get("codec_name"),
            "sample_rate_hz": _to_int(audio.get("sample_rate")),
            "channels": audio.get("channels"),
            "bitrate_bps": _to_int(audio.get("bit_rate")),
        },
    }


@app.post("/video/probe")
def probe_video(file: UploadFile = File(...), raw: bool = False):
    """Upload a video and get its metadata. Use ?raw=true for full ffprobe JSON."""
    suffix = Path(file.filename or "").suffix
    tmp_path = MEDIA_DIR / f"{uuid.uuid4().hex}{suffix}"

    try:
        with tmp_path.open("wb") as out:
            shutil.copyfileobj(file.file, out)
        # Same path because the volume is mounted at /media in both containers
        probe = run_ffprobe(str(tmp_path))
    finally:
        tmp_path.unlink(missing_ok=True)

    return probe if raw else summarize(probe)
```

### `docker-compose.yml`

```yaml
services:
  api:
    build: ./api            # Dockerfile must pip install: fastapi uvicorn[standard] python-multipart docker
    ports:
      - "8000:8000"
    environment:
      MEDIA_DIR: /media
      FFMPEG_CONTAINER: ffmpeg
    volumes:
      - media:/media
      - /var/run/docker.sock:/var/run/docker.sock   # lets the API run `docker exec`
    depends_on:
      - ffmpeg

  ffmpeg:
    image: jrottenberg/ffmpeg:6-ubuntu   # any image that includes ffprobe
    container_name: ffmpeg               # must match FFMPEG_CONTAINER
    entrypoint: ["sleep", "infinity"]    # keep it alive so we can exec into it
    volumes:
      - media:/media

volumes:
  media:
```

### Summary

The endpoint is `POST /video/probe`. It saves the upload to the shared volume, runs `ffprobe -print_format json -show_format -show_streams` inside the `ffmpeg` container, and returns a summary.

**Test it:**

```bash
curl -F "file=@sample.mp4" http://localhost:8000/video/probe
```

**Example response:**

```json
{
  "container": {"format": "mov,mp4,m4a,3gp,3g2,mj2", "duration_s": 12.48, "size_bytes": 4821002, "bitrate_bps": 3090000},
  "video": {"codec": "h264", "profile": "High", "level": 41, "pix_fmt": "yuv420p",
            "width": 1920, "height": 1080, "fps": 29.97, "bitrate_bps": 2950000,
            "nb_frames": 374, "color_space": "bt709", "rotation": null},
  "audio": {"codec": "aac", "sample_rate_hz": 48000, "channels": 2, "bitrate_bps": 128000}
}
```

Add `?raw=true` to get the full ffprobe JSON instead.

**Things to know:**

- **How the containers talk:** the API mounts `/var/run/docker.sock` and uses the Python `docker` SDK to `exec` into the `ffmpeg` container. Both containers mount the same `media` volume at `/media`, so the path is identical on both sides. The socket gives the API container broad control over Docker, so it's fine for local dev but worth rethinking for production.
- **Simpler alternative:** if you don't need ffmpeg isolated, install it in the API image (`apt-get install -y ffmpeg`) and replace `run_ffprobe` with a plain `subprocess.run(cmd, capture_output=True)`. That removes the socket mount and the second container for this feature.
- **Dependencies:** the API image needs `fastapi`, `uvicorn[standard]`, `python-multipart` (for uploads), and `docker`.
- **Level values:** `level` is ffprobe's raw integer. For H.264, divide by 10 (41 → 4.1). Other codecs use different scales.
- **Missing fields:** some fields, like per-stream `bit_rate` or `nb_frames`, can be `null` for certain containers (e.g. MKV or WebM). The container-level bitrate is the fallback.

If you'd rather probe files already on disk instead of uploading them, I can add a `GET /video/probe?path=...` variant that validates the path stays inside `/media`.
