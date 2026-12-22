# Labs Video Coding 2026

Labs repository for the **Video Coding** subject from the 2026-27 course.

## Content

- [Seminar 1](seminar1/) and [Practice 1](practice1/) cover image processing and compression.
- [Seminar 2](seminar2/README.md) introduces video processing and analysis with FFmpeg and FFprobe.
- [Practice 2](#practice-2) builds on the Seminar 2 API and includes our agent setup and task logs.

## Quick start — run the web app locally

### 1. Download the project

Open a terminal and run these commands with Git installed.

```bash
git clone https://github.com/u232017/Labs-Video-Coding-2026.git
cd Labs-Video-Coding-2026
```

Alternatively, [download the ZIP](https://github.com/u232017/Labs-Video-Coding-2026/archive/refs/heads/main.zip), extract it and open a terminal in the folder containing this README and `practice2`.

### 2. Start the server

Start Docker Desktop and wait for the engine to be ready. Make sure port 8000 is free. The containers include Python, FFmpeg and FFprobe. If you prefer to run Python directly, follow [Option B](#option-b--python-without-docker) and then continue to step 3.

```sh
docker compose -f practice2/architecture/compose.yaml up --build -d --wait
```

The first build needs an internet connection and may take several minutes. Once the command finishes, open [the health check](http://127.0.0.1:8000/health). You should see `{"status":"ok"}`.

### 3. Open and use the website

Open **[http://127.0.0.1:8000/ui/](http://127.0.0.1:8000/ui/)** in your browser. The root address opens the API documentation. The website is served under `/ui/`.

1. Click **Open video studio** or go directly to [Practice 2](http://127.0.0.1:8000/ui/practice2.html).
2. Click **Upload a file**. Choose your own MP4 or select the included seven-second clip at `practice2/architecture/app/frontend/bunny.mp4`.
3. Select **VP9**, click **Convert video** and wait for the WebM result. You can play it or download it.

The website works without the separate 20-second Big Buck Bunny file.

### 4. Stop the server

For Docker, run the following command from the project root. For Python, press Ctrl+C in the terminal running Uvicorn.

```sh
docker compose -f practice2/architecture/compose.yaml down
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
| [videos](practice2/architecture/services/videos/) | Video and audio tracks, metadata, GOP analysis, optical flow, histograms, chroma and resolution |
| [color](practice2/architecture/services/color/) | RGB and YUV conversion |
| [compression](practice2/architecture/services/compression/) | Mini-JPEG, DCT, wavelets, zigzag ordering and run-length coding |

### Endpoints

`GET /` opens Swagger UI and `GET /health` reports the service status. The operations below use `POST`. Send RGB values as JSON and upload files with the multipart field `image` or `video`.

| Route | Processing in Docker | Result |
| --- | --- | --- |
| `/color/rgb-to-yuv` | API | Y, U and V values |
| `/jpeg/encode` | API | Mini-JPEG size estimate and grayscale PSNR |
| `/image/resize`, `/image/chroma` | Worker | Resized or subsampled JPEG |
| `/image/compare-codecs` | Worker | JPEG and JPEG 2000 comparison for a byte budget |
| `/video/resolution` | API | Resized MP4, also saved in `practice2/video_outputs/` |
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

**Bring your own video.** The web app starts without a video, but you need to supply an input file to run a conversion. A short MP4 with H.264 video is a good first test. The 20-second Big Buck Bunny clip is excluded from Git.

1. [Download the project](#1-download-the-project) and open PowerShell in the repository root.
2. Choose one setup below. Both serve the web interface and API on port 8000.
3. Once the server is ready, follow [Convert your first video](#convert-your-first-video).

#### Option A — Docker Desktop

Start Docker Desktop and run these commands in PowerShell from the repository root. Check that port 8000 is free first. If you previously launched this lab as `s1_refactor`, stop that project before starting `practice2`. Changing the default name leaves existing containers running.

```powershell
$compose = 'practice2/architecture/compose.yaml'
docker compose -f $compose up --build -d --wait
Invoke-RestMethod http://127.0.0.1:8000/health
```

Expect `status: ok`. Docker Desktop should group `api` and `ffmpeg` under `practice2`. Only the API publishes a host port. Open [Swagger UI](http://127.0.0.1:8000/docs) to try the endpoints.

#### Option B — Python without Docker

Install Python 3.12 or 3.13 and make sure `ffmpeg` and `ffprobe` are on your PATH. The following PowerShell setup was tested with Python 3.13.12 on Windows. Stop the Docker API first if it occupies port 8000.

```powershell
python --version
ffmpeg -version
ffprobe -version
python -m venv "$env:USERPROFILE\venvs\video-coding"
$python = "$env:USERPROFILE\venvs\video-coding\Scripts\python.exe"
& $python -m pip install -r practice2/architecture/requirements.txt
Remove-Item Env:FFMPEG_URL -ErrorAction SilentlyContinue
& $python -m uvicorn practice2.architecture.app.main:app --host 127.0.0.1 --port 8000
```

Keep the terminal open. Wait for Uvicorn to report that startup is complete and check [server health](http://127.0.0.1:8000/health). Expect `{"status":"ok"}`. Press Ctrl+C in that terminal to stop the server.

### Convert your first video

1. Open the [Practice 2 workbench](http://127.0.0.1:8000/ui/practice2.html) in your browser. The [home page](http://127.0.0.1:8000/ui/) links to the other tools.
2. Click **Upload a file** and select a local file, or drag it into the upload area. You can select a file from any folder.
3. Select **VP9** and click **Convert video**. For the Python setup, this example requires FFmpeg with `libvpx-vp9` and, for audio, `libopus`.
4. Wait for the conversion to finish, then play or download the WebM result.

The home page plays a bundled 7-second preview. The processing tools start empty and only use the file you select.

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
