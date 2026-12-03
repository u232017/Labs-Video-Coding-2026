# Practice 1 S1 refactor

- `app/main.py` exposes the Exercise 4 endpoints with FastAPI.
- `services/` holds the S1 color, FFmpeg, DCT, DWT, zigzag, and run-length code.
- `tests/` runs the 52 S1 cases against the extracted services and exercises the resize API with FFmpeg.

For Exercise 5, run Docker Compose from the repository root.

```powershell
docker compose -f practice1/s1_refactor/compose.yaml up --build -d --wait
```

Open [Swagger UI](http://127.0.0.1:8000/docs). The API forwards resize and chroma requests to `http://ffmpeg:8000` on the Compose network. Only the API has a published port.

```powershell
docker compose -f practice1/s1_refactor/compose.yaml logs ffmpeg
docker compose -f practice1/s1_refactor/compose.yaml down
```

For local development, Python and FFmpeg must be on your PATH.

```powershell
python -m pip install -r practice1/s1_refactor/requirements.txt
python -m uvicorn practice1.s1_refactor.app.main:app
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) to go to Swagger UI. Use **Try it out** to reproduce the captured responses.

| Route | Example input | Response | Capture |
| --- | --- | --- | --- |
| `POST /color/rgb-to-yuv` | `{"r":255,"g":0,"b":0}` | Y, U, V values | [Swagger](screenshots/rgb-to-yuv.png) |
| `POST /image/resize` | JPEG or PNG, factor `2` | Resized JPEG | [Swagger](screenshots/resize.png) |
| `POST /image/chroma` | JPEG or PNG, sampling `4:2:0` | JPEG with the requested chroma sampling | [Swagger](screenshots/chroma.png) |
| `POST /jpeg/encode` | JPEG or PNG, quality `50` | Size in bytes and PSNR in dB | [Swagger](screenshots/mini-jpeg.png) |

## Exercise 6

In Swagger UI, open `POST /image/compare-codecs`, choose **Try it out**, upload a PNG or JPEG, and enter `target_size_bytes`. The API tries compression settings for JPEG and JPEG 2000 against the same size budget. The prompt log is in [PROMPTS.md](../PROMPTS.md#exercise-6--jpeg-vs-jpeg-2000).

The JSON response reports `size_bytes`, `target_met`, `psnr_db`, and `ssim` for each codec. If the tested settings cannot fit the budget, the API reports the smallest result it found and sets `target_met` to `false`. As in S1 Exercise 9, FFmpeg encodes with `mjpeg` and `jpeg2000` and calculates PSNR and SSIM in `yuv444p`. The service adjusts JPEG quality and JPEG 2000 layer rates to fit the budget. A `null` PSNR means the images compared by FFmpeg are identical.

### Verified request

With the API running on port 8000, run this from the repository root in PowerShell:

```powershell
curl.exe -f -F "image=@seminar1/Exercise4_sources/input/sonice-adventure-pose-1299062768.jpg" "http://127.0.0.1:8000/image/compare-codecs?target_size_bytes=100000"
```

The local API returned HTTP 200 with the following JSON:

```json
{
  "target_size_bytes": 100000,
  "jpeg": {
    "size_bytes": 97849,
    "target_met": true,
    "psnr_db": 39.244839,
    "ssim": 0.981871
  },
  "jpeg2000": {
    "size_bytes": 99645,
    "target_met": true,
    "psnr_db": 37.25112,
    "ssim": 0.977816
  }
}
```

## API tests and coverage

From the repository root in PowerShell, run:

```powershell
cd practice1/s1_refactor
docker compose build api
docker compose run api pytest
```

The suite runs the S1 tests and uses FastAPI's `TestClient` to exercise each endpoint. The image endpoints run FFmpeg inside the test container. Pytest reports line coverage for the API and services and exits with an error if total coverage falls below 70%. Use `docker compose run --rm api pytest` to remove the test container after it exits.

The verified Docker run passed 72 tests and reached 87.54% total line coverage.

## Chroma functions

From Python, call the four chroma functions from the repository root.

```python
from practice1.s1_refactor.services.chroma import compare_subsampling, extract_planes, blur_chroma, blur_luma

image = "seminar1/Exercise3_sources/image.png"
output = "chroma_output"
compare_subsampling(image, output)
extract_planes(image, output)
blur_chroma(output)
blur_luma(output)
```
