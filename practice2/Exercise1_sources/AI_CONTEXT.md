# Practice 2 agent guide

We started with the [Seminar 2 guide](../../seminar2/Exercise1_sources/AI_CONTEXT.md). It describes the earlier image API. This version identifies the current Python package, explains how to test video requests and gives us a way to check Docker changes without interrupting another lab.

## Find the right code

Run commands from the repository root. Start with the [project rules](../AGENTS.md). Follow a request from [the FastAPI route](../structure/app/main.py) to its [service](../structure/services/) and [tests](../structure/tests/). Both Docker images load `practice2.structure.app.main:app`.

The [Compose file](../structure/compose.yaml) exposes only the API on `127.0.0.1:8000`. The API can forward requests to `http://ffmpeg:8000` using `FFMPEG_URL`. Check the route first. For example, GOP inspection calls FFprobe locally. The worker has no forwarding URL, which prevents a loop.

Inside `services/`, use `images/` for image operations, `videos/` for video and audio tracks, `color/` for color conversion and `compression/` for mini-JPEG and its related coding algorithms. For example, GOP inspection lives in [videos/video_gop.py](../structure/services/videos/video_gop.py).

## Choose a check

| Change | What to verify |
| --- | --- |
| Docker configuration | Resolve Compose before and after. Compare project name, services, ports, mounts and worker health dependency. |
| Video processing | Use the same short clip for both runs. Check frame counts, dimensions or codecs with FFprobe, depending on the task. |
| API parameters | Try the original request, a valid new value and an invalid value. For `POST /video/gop`, omitting both `g` and `bf` should inspect the upload without re-encoding. |

For `POST /video/resolution`, upload a file as `video` or provide `practice2/bbb_mp4/BigBuckBunny_320x180.mp4`. Git ignores this sample. Without either input the route returns 503. Keep generated files under `practice2/video_outputs/`.

## Reusable PowerShell commands

```powershell
$compose = 'practice2/structure/compose.yaml'
docker compose -f $compose config --format json
docker compose -f $compose run --build --rm --no-deps api python -m pytest -q
```

The full suite checks the 70% coverage threshold in [pytest.ini](../structure/pytest.ini). For a live check, first confirm that port 8000 is free. If another lab owns it, identify that project before switching.

```powershell
docker compose -f $compose up --build -d --wait
Invoke-RestMethod http://127.0.0.1:8000/health
(Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/docs).StatusCode
```

## Reusable task prompt

> In Practice 2, reproduce [problem] using [input or command]. Change only [scope]. Keep [existing behavior] working. Repeat the check and record the before and after results, changed files and anything you could not verify.
