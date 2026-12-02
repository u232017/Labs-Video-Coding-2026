# Practice 1 prompts

AI responses are summarized where the full reply is unavailable in this log. Prompts originally written in Spanish are translated into English.

## Starting Practice 1

**My prompt**

> - Start a project called practice1 (continue from your S1 repo)
> - Create an API with FastAPI (recommended) or any framework you like
> - Add a GET /health endpoint that returns {"status": "ok"}
> - Write a Dockerfile and run the API inside a container
> Deliver: screenshot of /docs served from the container
> make this please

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

> - Move your S1 code into a clean structure: **`app/`** (API), **`services/`** (your classes), **`tests/`**
> - No copy-paste of one huge file: split it into modules that make sense. The AI can help, but **you** decide the structure
> - Your S1 tests must keep passing
>
> **Deliver: the repository structure and passing S1 tests.** The S1 material is in the `seminar1` folder. Use Docker containers and FFmpeg.

**AI response**

Refactored `seminar1` into `app/` for the FastAPI endpoints, `services/` for the color conversion, compression, and FFmpeg code, and `tests/` for the S1 suite. The original `first_seminar.py` still supports existing imports and runs the compression demos.

**53 tests passed locally** — all 52 original tests plus one that sends a PNG through the API and verifies the JPEG returned by FFmpeg.

Docker Compose defines separate API and test containers, both with FFmpeg installed. Compose configuration validation passed. The container build and test run are pending because Docker Desktop is manually paused. After unpausing it, run this from the repository root:

```powershell
docker compose -f seminar1/compose.yaml --profile test run --build --rm tests
```

## Practice 1 location and prompt log

**My prompt**

> Don't refactor Seminar 1. Create something new inside Practice 1. You can decide how to organize it. Please record the prompts I give you in PROMPTS.md.

**AI response**

I placed the refactor in `practice1/s1_refactor` and verified that `seminar1` matched the original repository state. All 53 tests passed locally, and I recorded the prompts.

## Simplifying the project structure

**My prompt**

> Remove the __init__.py files if they aren't needed, and remove anything unnecessary.

**AI response**

I removed the four `__init__.py` files and updated the imports and Dockerfile. All 53 tests passed locally.

## Chroma exercise

**My prompt**

> Seminar 1 had an exercise for separating chroma channels that used shell commands. Create a file called chroma.py and run those commands through subprocess.

**AI response**

I added `chroma.py` with FFmpeg calls through `subprocess.run` to compare subsampling formats, extract Y, U, and V, and compare the two types of blur. I verified the 12 generated images and ran all 53 tests.

## Four chroma functions

**My prompt**

> I don't like this version. Keep it like my original exercise, with four functions: one to blur chroma, one to blur luma, one to separate the three channels, and one to convert to the four YUV formats.

**AI response**

I split `chroma.py` into four functions: `blur_chroma()`, `blur_luma()`, `extract_planes()`, and `compare_subsampling()`. I tested both blur functions separately after extracting the channels. The full exercise produced 12 images, and all 53 tests passed.

## Simplifying chroma.py

**My prompt**

> Keep it as simple and clean as possible. Skip unusual helper functions and filler. Write it like someone who is still learning.

**AI response**

I replaced the helper with direct `subprocess.run` calls in the four functions and removed the command-line code. I updated the imports to use `colorTranslator.py`, verified the 12 generated images, and ran all 53 tests.


## Four API endpoints

**My prompt**

> **4) Four endpoints**
>
> - **`POST /color/rgb-to-yuv`** - JSON in, JSON out
> - **`POST /image/resize`** - upload an image, get the resized image back
> - **`POST /image/chroma`** - upload an image, choose 4:4:4 / 4:2:2 / 4:2:0, get it back
> - **`POST /jpeg/encode`** - your mini-JPEG: returns the size and the PSNR in main.py make this

**AI response**

I added the four routes in `main.py` and kept the previous resize URL working. I verified all three JPEG sampling formats and tested the mini-JPEG size and grayscale PSNR. All 53 existing tests passed.

## Calling services from the POST routes

**My prompt**

> The POST routes need to call the services.

**AI response**

I moved the FFmpeg command for chroma subsampling into the chroma service. All four POST routes now call their respective services. I verified all three chroma modes and ran the 53 tests.

## Exercise 4 checkpoint

**My prompt (translated)**

> I have finished exercises 1, 2 and 3. Start exercise 4 from the two separate Dockerfiles and the refactored S1 code. Complete the API main file, keep tests out of Docker for now, and remove Docker Compose because it belongs to a later exercise.

**AI response**

I kept the original Dockerfiles in their exercise folders and documented how to run the four POST endpoints locally with FFmpeg on the PATH. I removed the combined Dockerfile and Compose file, restored compatibility with the existing resize test, and ran all 53 tests locally. All four endpoints returned HTTP 200 in Swagger, and I saved the captures.

## Exercise 5 with Docker Compose

**My prompt (translated)**

> Ignore the existing Exercise 5 folder and complete Exercise 5 using `Dockerfile.api` and `Dockerfile.ffmpeg`.

**AI response**

I configured Compose in `s1_refactor` to build both services. The API forwards resize and chroma requests to FFmpeg over HTTP. Compose configuration validated and all 53 local tests passed. Docker Desktop was paused, so the two-container run remained pending.

## Changes to the Dockerfiles

**My prompt (translated)**

> Why did you add those details to the Dockerfiles?

**AI response**

The API Dockerfile installs the refactored app's dependencies and copies its modules. The FFmpeg Dockerfile starts an internal HTTP server so it can receive resize and chroma requests. HTTP was an implementation choice allowed by the exercise.
