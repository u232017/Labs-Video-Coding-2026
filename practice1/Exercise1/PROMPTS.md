
 
- Gemini: To complete your `practice1` assignment, follow these step-by-step instructions. Since I cannot access your local filesystem or Docker daemon directly, you will need to run these commands on your machine to generate the final screenshot.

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

Refactored `seminar1` into `app/` for the FastAPI endpoints, `services/` for the color conversion, compression, and FFmpeg code, and `tests/` for the S1 suite. The original `first_seminar.py` still supports existing imports and runs the compression demos.

**53 tests passed locally** — all 52 original tests plus one that sends a PNG through the API and verifies the JPEG returned by FFmpeg.

Docker Compose defines separate API and test containers, both with FFmpeg installed. Compose configuration validation passed. The container build and test run are pending because Docker Desktop is manually paused. After unpausing it, run this from the repository root:

```powershell
docker compose -f seminar1/compose.yaml --profile test run --build --rm tests
```


Refactored `seminar1` into `app/` for the FastAPI endpoints, `services/` for the color conversion, compression, and FFmpeg code, and `tests/` for the S1 suite. The original `first_seminar.py` still supports existing imports and runs the compression demos.

**53 tests passed locally** — all 52 original tests plus one that sends a PNG through the API and verifies the JPEG returned by FFmpeg.

Docker Compose defines separate API and test containers, both with FFmpeg installed. Compose configuration validation passed. The container build and test run are pending because Docker Desktop is manually paused. After unpausing it, run this from the repository root:

```powershell
docker compose -f seminar1/compose.yaml --profile test run --build --rm tests
```
