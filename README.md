# Labs Video Coding 2026

Labs repository for the **Video Coding** subject from the 2026-27 course.

## Content

We'll update this repository with every exercise, implementation and result obtained throughout the video coding labs.

## Usage

Clone the repository and access the laboratory that you want to execute:

```bash
git clone https://github.com/u232017/Labs-Video-Coding-2026.git
cd Labs-Video-Coding-2026
```

## Author

**u232017**

## Contributors

**u232017**, **u198612**

## Practice 1 - Exercise 8

This FastAPI service converts RGB to YUV, resizes images, changes chroma subsampling, estimates mini-JPEG size and reconstruction quality, and compares JPEG with JPEG 2000 against a shared byte budget.

### Architecture

Both containers run `app/main.py`. The public API validates PNG and JPEG uploads with Pillow and processes RGB-to-YUV and mini-JPEG in Python. It forwards resize, chroma, and codec comparison over HTTP to the internal worker using `FFMPEG_URL`. The worker invokes FFmpeg through the modules in `services/`. With `FFMPEG_URL` unset, the API uses FFmpeg from the local PATH.

```mermaid
flowchart LR
    Client["curl or Swagger UI"] -->|"127.0.0.1:8000"| API["Public API · FastAPI"]
    API --> Color["colorTranslator.py"]
    API --> JPEG["mini_jpeg.py · DCT, zigzag and run-length encoding"]
    API -->|"Validated PNG over HTTP"| Worker["Internal FFmpeg worker · FastAPI"]
    Worker --> Services["resize.py, chroma.py, codec_comparison.py"]
    Services --> FFmpeg["FFmpeg binary"]
```

### How to run

From the repository root in PowerShell, with Docker running:

```powershell
docker compose -f practice1/s1_refactor/compose.yaml up --build -d --wait
```

For a local run with Python and FFmpeg on the PATH:

```powershell
python -m pip install -r practice1/s1_refactor/requirements.txt
Remove-Item Env:FFMPEG_URL -ErrorAction SilentlyContinue
python -m uvicorn practice1.s1_refactor.app.main:app
```

Open [Swagger UI](http://127.0.0.1:8000/docs).

### curl examples

Run from the repository root in PowerShell.

```powershell
$apiUrl = "http://127.0.0.1:8000"
$sampleImage = "seminar1/Exercise4_sources/input/sonice-adventure-pose-1299062768.jpg"

# GET / redirects to Swagger UI.
curl.exe -fsS -L --output swagger.html "$apiUrl/"

# GET /health
curl.exe -fsS "$apiUrl/health"

# POST /color/rgb-to-yuv
'{"r":255,"g":0,"b":0}' | curl.exe -fsS -H "Content-Type: application/json" --data-binary "@-" "$apiUrl/color/rgb-to-yuv"

# POST /image/resize
curl.exe -fsS -F "image=@$sampleImage" --output resized.jpg "$apiUrl/image/resize?factor=2&algorithm=lanczos"

# POST /images/resize (compatibility alias)
curl.exe -fsS -F "image=@$sampleImage" --output resized-alias.jpg "$apiUrl/images/resize?factor=2"

# POST /image/chroma
curl.exe -fsS -F "image=@$sampleImage" --output chroma-420.jpg "$apiUrl/image/chroma?sampling=4%3A2%3A0"

# POST /jpeg/encode
curl.exe -fsS -F "image=@$sampleImage" "$apiUrl/jpeg/encode?quality=50"

# POST /image/compare-codecs
curl.exe -fsS -F "image=@$sampleImage" "$apiUrl/image/compare-codecs?target_size_bytes=100000"
```
