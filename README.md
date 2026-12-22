# Labs Video Coding 2026

Labs repository for the **Video Coding** subject from the 2026-27 course.

## Content

- [Seminar 1](seminar1/) and [Practice 1](practice1/) cover image processing and compression.
- [Seminar 2](seminar2/README.md) introduces video processing and analysis with FFmpeg and FFprobe.
- [Practice 2](#practice-2) builds on the Seminar 2 API and includes our agent setup and task logs.

## Usage

Clone the repository and run the commands below from its root.

```bash
git clone https://github.com/u232017/Labs-Video-Coding-2026.git
cd Labs-Video-Coding-2026
```

## Author

**u232017**

## Contributors

**u232017**, **u198612**

## Practice 2

The [FastAPI application](practice2/architecture/app/main.py) combines the image tools from Practice 1 with the video tools from Seminar 2. Use [Swagger UI](http://127.0.0.1:8000/docs) to upload files, inspect encoded frames or download processed media.

### Architecture

[Docker Compose](practice2/architecture/compose.yaml) starts two containers from the same Python entry point, `practice2.architecture.app.main:app`. Both images include FFmpeg and FFprobe. Only `api` publishes a port on the host. It waits for the internal worker's health check before starting.

```mermaid
flowchart TB
    Client["Swagger UI or curl"]
    subgraph API["api · 127.0.0.1:8000"]
        Routes["FastAPI · app/main.py"]
        Python["RGB to YUV and mini-JPEG"]
        Local["Resolution, audio tracks, track inspection and GOP"]
        Visual["Motion vectors and YUV histograms"]
        Forward["HTTP client · httpx"]
        Routes --> Python
        Routes --> Local
        Routes --> Visual
        Routes --> Forward
    end
    subgraph Worker["ffmpeg · internal port 8000"]
        WorkerRoutes["FastAPI · app/main.py"]
        Images["Image resize, chroma and codec comparison"]
        Video["Video chroma and metadata"]
        WorkerRoutes --> Images
        WorkerRoutes --> Video
    end
    Client -->|"HTTP"| Routes
    Forward -->|"Multipart POST to http://ffmpeg:8000"| WorkerRoutes
    WorkerRoutes -.->|"JPEG, MP4 or JSON"| Forward
    Sample["bbb_mp4 · read-only"] -->|"Optional resolution input"| Local
    Local -->|"Resized MP4"| Output["video_outputs"]
```

The API sets `FFMPEG_URL=http://ffmpeg:8000`. It sends validated images as PNG and forwards video uploads for chroma and metadata processing. The worker has no `FFMPEG_URL`, so it runs the corresponding [service modules](practice2/architecture/services/) locally. A standalone API without this variable also runs these operations locally.

### Service folders

| Folder | Responsibilities |
| --- | --- |
| [images](practice2/architecture/services/images/) | Resize, chroma sampling and JPEG vs JPEG 2000 comparison |
| [videos](practice2/architecture/services/videos/) | Video and audio tracks, metadata, GOP analysis, optical flow, histograms, chroma, resolution and color effects |
| [color](practice2/architecture/services/color/) | RGB and YUV conversion, still-image color effects |
| [compression](practice2/architecture/services/compression/) | Mini-JPEG, DCT, wavelets, zigzag ordering and run-length coding |

### Endpoints

`GET /` opens Swagger UI and `GET /health` reports the service status. The operations below use `POST`. Send RGB values as JSON and upload files with the multipart field `image` or `video`.

| Route | Processing in Docker | Result |
| --- | --- | --- |
| `/color/rgb-to-yuv` | API | Y, U and V values |
| `/image/color-effects` | API | Apply a color effect to a PNG or JPEG upload; returns PNG |
| `/jpeg/encode` | API | Mini-JPEG size estimate and grayscale PSNR |
| `/image/resize`, `/image/chroma` | Worker | Resized or subsampled JPEG |
| `/image/compare-codecs` | Worker | JPEG and JPEG 2000 comparison for a byte budget |
| `/video/resolution` | API | Resized MP4, also saved in `practice2/video_outputs/` |
| `/video/color-effects` | API | Full video with the selected color effect; codec selects WebM or MP4 output |
| `/video/chroma` | Worker | MP4 with the selected chroma sampling |
| `/video/metadata` | Worker | First video stream metadata |
| `/video/audio-tracks` | API | ZIP with a 20-second MP4 containing AAC, MP3 and AC-3 tracks, plus an FFprobe report |
| `/video/tracks` | API | MP4 track count, types and codecs |
| `/video/motion-vectors` | API | MP4 with a block grid and optical-flow arrows |
| `/video/yuv-histogram` | API | MP4 with Y, U and V histograms for each frame |
| `/video/gop` | API | Frame types in presentation order and encoded sizes in bytes |
| `/video/codec-convert` | API | Choose VP8, VP9 or AV1 for WebM, or H.265 for MP4 |
| `/ai-check/video/metadata/gemini`, `/ai-check/video/metadata/claude` | Worker | Two alternative FFprobe reports from Seminar 2 |

### Run Practice 2

Start Docker Desktop and run these commands in PowerShell from the repository root. Check that port 8000 is free first. If you previously launched this lab as `s1_refactor`, stop that project before starting `practice2`. Changing the default name leaves existing containers running.

```powershell
$compose = 'practice2/architecture/compose.yaml'
docker compose -f $compose up --build -d --wait
Invoke-RestMethod http://127.0.0.1:8000/health
```

Expect `status: ok`. Docker Desktop should group `api` and `ffmpeg` under `practice2`. Only the API publishes a host port. Open [Swagger UI](http://127.0.0.1:8000/docs) to try the endpoints.

Apply the same effect choices (`original`, `sepia`, `black-and-white` or `negative`) to an image or video:

```sh
curl -X POST 'http://127.0.0.1:8000/image/color-effects?effect=sepia' -F 'image=@photo.png' -o sepia.png
curl -X POST 'http://127.0.0.1:8000/video/color-effects?effect=sepia&codec=H.265' -F 'video=@clip.mp4' -o sepia.mp4
```

In the Practice 2 workbench, select a color effect alongside the target codec. The video resolution endpoint also accepts the `effect` query parameter to combine a color effect with a requested output resolution.

### Run locally without Docker

Install Python 3.12 and make sure `ffmpeg` and `ffprobe` are on your PATH. Stop the Docker API first if it occupies port 8000.

```powershell
python -m pip install -r practice2/architecture/requirements.txt
Remove-Item Env:FFMPEG_URL -ErrorAction SilentlyContinue
python -m uvicorn practice2.architecture.app.main:app
```

### Image and color examples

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

### Video examples

Set `$video` to an existing clip. Git excludes the Big Buck Bunny sample shown here. Only `/video/resolution` can use that sample without an upload. It returns HTTP 503 if both inputs are missing.

```powershell
$apiUrl = "http://127.0.0.1:8000"
$video = "practice2/bbb_mp4/BigBuckBunny_320x180.mp4"

curl.exe -fsS -F "video=@$video" "$apiUrl/video/metadata"
curl.exe -fsS -F "video=@$video" "$apiUrl/video/tracks"
curl.exe -fsS -F "video=@$video" --output resized.mp4 "$apiUrl/video/resolution?resolution=640x360"
curl.exe -fsS -F "video=@$video" --output original.json "$apiUrl/video/gop"
curl.exe -fsS -F "video=@$video" --output encoded.json "$apiUrl/video/gop?g=48&bf=2"
curl.exe -fsS -F "video=@$video" --output converted.webm "$apiUrl/video/codec-convert?codec=VP9"
```

Compare `sequence` and `frames` in the two JSON files. The first request inspects the original video. The second re-encodes it with H.264, a maximum GOP length of 48 frames and up to two consecutive B-frames.

### Tests and shutdown

Run the full test suite in a temporary container from the repository root.

```powershell
docker compose -f practice2/architecture/compose.yaml run --build --rm --no-deps api python -m pytest -q
```

Stop Practice 2 when you finish.

```powershell
docker compose -f practice2/architecture/compose.yaml down
```
