# AI context for Labs Video Coding 2026

This repository contains exercises and results for the 2026–27 Video Coding course. Start with the directory for the exercise you are changing.

## Repository layout

| Path | Role |
| --- | --- |
| [`seminar1/`](seminar1/) | Original seminar implementations in `first_seminar.py`, their pytest suite, and exercise inputs and results. |
| [`practice1/s1_refactor/`](practice1/s1_refactor/) | Practice 1 FastAPI application. `app/main.py` handles HTTP and upload validation. `services/` contains image processing and FFmpeg calls. `tests/` covers both layers. |
| [`practice1/Exercise*_sources/`](practice1/) | Exercise evidence, sample media, prompt logs, and write-ups. Exercise 2 also has a standalone FFmpeg Dockerfile. |
| `seminar2/s1_refactor/` | Copy present in the working tree. Its Dockerfiles, tests, and pytest configuration still refer to the `practice1` package or paths. Target the intended lab explicitly when editing or running tests. |

Use the [root README](README.md) for startup instructions and example requests. The [Exercise 5 answer](practice1/Exercise5_sources/ANSWER.md) records a design using filenames and a shared `/data` volume. The current Practice 1 Compose setup uses the multipart HTTP flow below.

## Practice 1 architecture and conventions

- Both Compose services run `practice1.s1_refactor.app.main:app`. The `api` service publishes `127.0.0.1:8000` and sets `FFMPEG_URL=http://ffmpeg:8000`. The internal `ffmpeg` service runs without `FFMPEG_URL` and provides the health check that the API waits for.
- FastAPI validates request parameters. Pillow opens PNG or JPEG uploads, checks pixel limits, and converts images to RGB. Upload routes expect a multipart field named `image` and use query parameters for operation settings.
- `/color/rgb-to-yuv` and `/jpeg/encode` run in Python and return JSON. Mini-JPEG uses grayscale blocks, DCT, quantization, zigzag ordering, and run-length encoding to estimate size and reconstruction quality.
- `/image/resize`, `/image/chroma`, and `/image/compare-codecs` call FFmpeg-backed services. With `FFMPEG_URL` set, the API sends a normalized PNG as multipart data via `httpx` to the matching worker route. With the variable unset, the same route calls its service locally.
- Keep HTTP validation and response handling in `app/main.py` and image processing in the relevant service module. Resize and chroma return `image/jpeg`. Codec comparison returns JSON. Preserve `/images/resize` as a compatibility alias for `/image/resize`. `/` redirects to `/docs`, and `/health` serves the health probe.
- Keep exercise inputs and results with their `ExerciseN_sources/` directories. Use per-request temporary directories for intermediate media and leave bytecode and coverage data out of source changes.

## How we call FFmpeg

The Python code calls the `ffmpeg` executable via `subprocess.run` with an argument list and `check=True`. Keep paths as individual arguments so spaces are handled correctly. Use validated values for filters and encoder options. Local runs resolve the executable from PATH. The Practice 1 Dockerfiles copy it from `mwader/static-ffmpeg`.

- [`resize.py`](practice1/s1_refactor/services/resize.py) uses a scale filter to divide dimensions by the requested factor and optionally sets `-sws_flags`. [`chroma.py`](practice1/s1_refactor/services/chroma.py) maps requested sampling ratios to FFmpeg pixel formats. The routes read the resulting JPEG bytes before cleaning up their temporary directories.
- [`codec_comparison.py`](practice1/s1_refactor/services/codec_comparison.py) encodes single images with `mjpeg` and `jpeg2000`, checks actual file sizes against the same budget, and parses PSNR and SSIM from FFmpeg's stderr. It reports the selected size and whether the target was met for each codec.

## How we test

Run these PowerShell commands from the repository root. Install the pinned runtime and test dependencies into your Python environment first. The full Practice 1 suite needs an FFmpeg build on PATH with the JPEG and JPEG 2000 encoders and the PSNR and SSIM filters.

```powershell
python -m pip install -r practice1/s1_refactor/requirements.txt -r practice1/s1_refactor/requirements-test.txt
python -B -m pytest -v -p no:cacheprovider seminar1
python -B -m pytest -c practice1/s1_refactor/pytest.ini practice1/s1_refactor/tests
```

- Seminar 1 tests cover the original algorithms and mock FFmpeg for resizing. Practice 1's `test_s1.py` covers the refactored algorithms and mocks `subprocess.run` for resize command construction, validation, and error propagation.
- Practice 1's `test_api.py` uses FastAPI's `TestClient` and deterministic Pillow-generated uploads. Its client fixture clears `FFMPEG_URL`, so resize, chroma, and codec comparison exercise the local executable. The suite also checks response formats, input validation, and the resize alias.
- Practice 1's `pytest.ini` reports missing lines and requires at least 70% coverage across `app/` and `services/`. Run the full suite when checking that threshold. Use an explicit test directory because the lab copies have matching test filenames and different package expectations.
- To check API-to-worker forwarding, start Compose and send a real request using the [README examples](README.md). The configurable HTTP path is outside the local `TestClient` fixture's scope. The GitHub Actions workflow runs Python CodeQL analysis.

The Practice 1 API image includes pytest and FFmpeg. To run its suite with the Docker environment and the coverage configuration, use this command from the root with Docker running.

```powershell
docker compose -f practice1/s1_refactor/compose.yaml run --build --rm --no-deps api python -B -m pytest
```
