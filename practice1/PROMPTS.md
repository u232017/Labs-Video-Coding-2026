# Practice 1 prompts

AI responses are summarized where the full reply is unavailable in this log. Prompts originally written in Spanish are translated into English.

## Starting Practice 1

**My prompt**

> Create a `practice1` project in the existing Seminar 1 repository. Build a FastAPI application with `GET /health` returning `{"status": "ok"}`. Write a Dockerfile, start the API in its container, and capture a screenshot of `/docs` served by that container.

**AI response (Gemini)**

To complete your `practice1` assignment, follow these step-by-step instructions. Since I cannot access your local filesystem or Docker daemon directly, you will need to run these commands on your machine to generate the final screenshot.

**`main.py`**

```python
from fastapi import FastAPI

app = FastAPI(title="Practice 1 API", version="1.0.0")

@app.get("/health")
def health_check():
    return {"status": "ok"}

```

**`Dockerfile`**

```dockerfile
FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir "fastapi[standard]"

COPY main.py .

EXPOSE 8000

CMD ["fastapi", "run", "main.py", "--port", "8000"]

```

*(Note: `fastapi run` binds to `0.0.0.0` by default, which is required so you can access the container from your host browser).*

### 2. Build and Run the Docker Container

Make sure Docker Desktop (or the Docker daemon) is running, then execute these commands inside the `practice1` directory:

```bash
# Build the Docker image
docker build -t practice1-api .

# Run the container mapping port 8000
docker run -d -p 8000:8000 --name practice1-container practice1-api

```

### 3. Verify & Capture Deliverable

1. Open your browser and go to **`http://localhost:8000/docs`**.
2. Expand the **`GET /health`** endpoint, click **Try it out**, and click **Execute** to verify it returns `{"status": "ok"}` with a `200` status code.
3. Take a screenshot of the browser window (including the `localhost:8000/docs` URL bar and the `/health` endpoint) for your submission.
4. *(Optional)* Commit your new `practice1` folder to your S1 Git repository:
```bash
git add .
git commit -m "Add practice1 FastAPI app and Dockerfile"
git push

```

## S1 structure

**My prompt**

> Organize the Seminar 1 code from `seminar1/` into `app/` for the API, `services/` for the processing logic, and `tests/` for verification. Split the implementation into modules by responsibility. Use Docker and FFmpeg, and deliver the resulting project structure with the original Seminar 1 tests passing.

**AI response**

Refactored `seminar1` into `app/` for the FastAPI endpoints, `services/` for the color conversion, compression, and FFmpeg code, and `tests/` for the S1 suite. The original `first_seminar.py` still supports existing imports and runs the compression demos.

**53 tests passed locally** — all 52 original tests plus one that sends a PNG through the API and verifies the JPEG returned by FFmpeg.

Docker Compose defines separate API and test containers, both with FFmpeg installed. Compose configuration validation passed. The container build and test run are pending because Docker Desktop is manually paused. After unpausing it, run this from the repository root:

```powershell
docker compose -f seminar1/compose.yaml --profile test run --build --rm tests
```

## Practice 1 location and prompt log

**My prompt**

> Keep `seminar1/` as it is and create a separate implementation under `practice1/`. Choose a suitable structure for the new code and record my prompts in `PROMPTS.md`.

**AI response**

I placed the refactor in `practice1/s1_refactor` and verified that `seminar1` matched the original repository state. All 53 tests passed locally, and I recorded the prompts.

## Simplifying the project structure

**My prompt**

> Remove any `__init__.py` files and other project files that are unnecessary. Verify that imports and tests still work after the cleanup.

**AI response**

I removed the four `__init__.py` files and updated the imports and Dockerfile. All 53 tests passed locally.

## Chroma exercise

**My prompt**

> Create `chroma.py` for the Seminar 1 exercise that separates the image channels. Reuse the original FFmpeg shell commands and invoke them from Python with `subprocess`.

**AI response**

I added `chroma.py` with FFmpeg calls through `subprocess.run` to compare subsampling formats, extract Y, U, and V, and compare the two types of blur. I verified the 12 generated images and ran all 53 tests.

## Four chroma functions

**My prompt**

> Revise `chroma.py` to follow my original exercise with four functions. One should blur chroma, one should blur luma, one should extract the three channels, and one should convert the input to the four YUV formats used in the exercise.

**AI response**

I split `chroma.py` into four functions: `blur_chroma()`, `blur_luma()`, `extract_planes()`, and `compare_subsampling()`. I tested both blur functions separately after extracting the channels. The full exercise produced 12 images, and all 53 tests passed.

## Simplifying chroma.py

**My prompt**

> Simplify `chroma.py` so the four functions are easy for a beginner to follow. Use straightforward Python and keep only the helpers and comments that clarify the processing steps.

**AI response**

I replaced the helper with direct `subprocess.run` calls in the four functions and removed the command-line code. I updated the imports to use `colorTranslator.py`, verified the 12 generated images, and ran all 53 tests.


## Four API endpoints

**My prompt**

> Implement these four POST routes in `app/main.py`.
>
> - `/color/rgb-to-yuv` accepts RGB values as JSON and returns YUV values as JSON.
> - `/image/resize` accepts an image upload and returns the resized image.
> - `/image/chroma` accepts an image upload and a sampling choice of `4:4:4`, `4:2:2`, or `4:2:0`, then returns the processed image.
> - `/jpeg/encode` runs the mini-JPEG encoder and returns the encoded size and PSNR.

**AI response**

I added the four routes in `main.py` and kept the previous resize URL working. I verified all three JPEG sampling formats and tested the mini-JPEG size and grayscale PSNR. All 53 existing tests passed.

## Calling services from the POST routes

**My prompt**

> Connect the four POST handlers to the corresponding functions in `services/`. Keep request handling in the API and reuse the image-processing implementations already in the service modules.

**AI response**

I moved the FFmpeg command for chroma subsampling into the chroma service. All four POST routes now call their respective services. I verified all three chroma modes and ran the 53 tests.

## Exercise 4 checkpoint

**My prompt (translated)**

> Exercises 1–3 are complete. For Exercise 4, use the refactored Seminar 1 code and the two existing Dockerfiles to complete the FastAPI entry point. Keep test execution outside Docker for this exercise and remove the Compose file, which belongs to a later exercise.

**AI response**

I kept the original Dockerfiles in their exercise folders and documented how to run the four POST endpoints locally with FFmpeg on the PATH. I removed the combined Dockerfile and Compose file, restored compatibility with the existing resize test, and ran all 53 tests locally. All four endpoints returned HTTP 200 in Swagger, and I saved the captures.

## Exercise 5 with Docker Compose

**My prompt (translated)**

> Complete Exercise 5 using the existing `Dockerfile.api` and `Dockerfile.ffmpeg` as the basis for the Compose setup. Work independently of the existing Exercise 5 folder.

**AI response**

I configured Compose in `s1_refactor` to build both services. The API forwards resize and chroma requests to FFmpeg over HTTP. Compose configuration validated and all 53 local tests passed. Docker Desktop was paused, so the two-container run remained pending.

## Changes to the Dockerfiles

**My prompt (translated)**

> Explain the changes you made to each Dockerfile, what each change does, and why it was needed for Exercise 5.

**AI response**

The API Dockerfile installs the refactored app's dependencies and copies its modules. The FFmpeg Dockerfile starts an internal HTTP server so it can receive resize and chroma requests. HTTP was an implementation choice allowed by the exercise.

## Exercise 6 — JPEG vs JPEG 2000

**My prompt (translated)**

> For Exercise 6, expose the JPEG versus JPEG 2000 comparison from Seminar 1 Exercise 9 as an API service. Accept an uploaded image and a target file size, and return JSON with PSNR and SSIM for each codec. Record every prompt in `PROMPTS.md` and document any changes I made by hand.

**AI response (summary)**

Added `POST /image/compare-codecs`. The service tests compression settings against a shared byte budget and reports PSNR, SSIM, and actual encoded size for each codec.

**Manual fixes**

No student-made fixes were reported for this exercise.

**My follow-up prompts (translated)**

> Compare the new codec service with the original Seminar 1 implementation. Is the processing identical? Identify any differences in the encoding steps and quality metrics.

> Implement Seminar 1 Exercise 9 as a new service. Reuse the original encoder settings and metric calculations wherever possible, and limit changes to what the API interface requires.

**AI response (summary)**

The first implementation used Pillow and calculated the metrics in RGB. The revised service uses the original FFmpeg encoders and `yuv444p` metric filters. It adds a search for settings that fit the target size and reads the metric values into the JSON response.

**Manual fixes**

No student-made fixes were reported for this revision.

**My final prompts (translated)**

> Verify that the codec endpoint accepts an image and a target file size and returns JSON with PSNR and SSIM for both JPEG and JPEG 2000.

> Prepare the Exercise 6 deliverables. Verify that the codec comparison endpoint works and update `PROMPTS.md` with the prompts and relevant results.

**AI response (summary)**

Verified the endpoint over HTTP with the original Seminar 1 image and a 100,000-byte target. Both codecs met the target. Added the request and captured JSON response to the README.

## API tests and coverage

**My prompt (translated)**

> Use FastAPI’s `TestClient` to test every endpoint. Make the suite runnable with `docker compose run api pytest`, and configure `pytest-cov` to fail the run if coverage falls below 70%.

**AI response (summary)**

Expanded the API tests, added the dependencies and test configuration to the API image, and set a 70% line coverage threshold for the app and services. The Docker run passed all 72 tests with 87.54% total coverage. The AI adjusted the chroma tests to compare relative JPEG sampling factors after the initial Docker run.

**One AI-generated test that was wrong and how it was fixed**

The first version of `test_chroma_returns_requested_sampling` assumed that Pillow's `get_sampling()` would return a known code for every valid JPEG sampling layout. In Docker, it returned `-1` for FFmpeg's 4:4:4 and 4:2:2 outputs, so the test failed even though FFmpeg produced the requested sampling.

I asked the AI to generate the tests. The AI fixed the assertion by reading the sampling factors from the JPEG header and comparing the luma factors with those of both chroma components. The expected horizontal and vertical ratios are 1:1 and 1:1 for 4:4:4, 2:1 and 1:1 for 4:2:2, and 2:1 and 2:1 for 4:2:0. All three cases passed on the next Docker run.

**Manual fixes**

No student-made fixes were reported for this exercise.

## `s1_refactor` architecture diagram

**My prompt**

> Create a Mermaid architecture diagram from the code in `practice1/s1_refactor`. Show the public FastAPI service, the internal FFmpeg worker, and how requests reach the relevant processing modules.

**Codex response (summary)**

Codex reviewed `s1_refactor` and created a Mermaid diagram of the API and FFmpeg worker. The Exercise 8 README includes the diagram, explains what the service does and how to run it with Docker Compose or locally, and provides a `curl` example for each endpoint.

## Docker image and Compose review

**My prompt**

> Review both Dockerfiles and `compose.yaml` in `practice1/s1_refactor` for image size, root privileges, layer caching, and secrets. Apply accepted changes while preserving the API, worker health check, and `docker compose run api pytest`.
>
> Use distinct tags and `docker images` to measure both images before and after. In `AI_REVIEW.md`, record the sizes, explain any missing measurements, and justify why each suggestion was accepted or rejected.

**Codex response (summary)**

Codex recommended running both containers as non-root, pinning the FFmpeg source image to a digest, and keeping the existing dependency layers for build caching. It recommended keeping FFmpeg and the test dependencies in the API image because the Compose tests use them, keeping targeted file copies to avoid bloating the images, and leaving `FFMPEG_URL` as a regular environment variable because it contains only an internal URL. Docker denied access to the engine, so no image sizes were measured and no Docker files were changed.
## Exercise 10 — Defensive API review

**My prompt**

> Review my FastAPI image endpoints for upload size limits, unreadable images, filename handling, and concurrent processing. Use small local fixtures to verify input validation, inspect filesystem and concurrency controls in the code, and fix any confirmed gaps you can verify safely. Run the existing tests and record each scenario, result, and fix in `AI_ATTACKS.md`. Link the fix commit if available.

**Codex response (summary)**

Codex added a 64 MiB image file limit and a boundary test that checks HTTP 413 and confirms the health endpoint still responds. The Practice 1 suite passed 73 tests with 87.67% coverage. See [AI_ATTACKS.md](AI_ATTACKS.md) for the findings and verification limits.

## Big Buck Bunny resolution

**My prompt**

> Add `POST /video/resolution` in `seminar2/s1_refactor/app/main.py`. Accept a video upload and target width and height, use Big Buck Bunny if no file is supplied, and return the converted MP4. Use FFmpeg in the backend and verify the output resolution. Save this prompt in `PROMPTS.md`.
