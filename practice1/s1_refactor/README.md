# Practice 1 S1 refactor

- `app/main.py` exposes the Exercise 4 endpoints with FastAPI.
- `services/` holds the S1 color, FFmpeg, DCT, DWT, zigzag, and run-length code.
- `tests/` runs the 52 S1 cases against the extracted services and exercises the resize API with FFmpeg.

`Dockerfile.api` and `Dockerfile.ffmpeg` are copies of the recipes from Exercises 1 and 2. Build each with its original exercise directory as the context.

```powershell
docker build -f practice1/s1_refactor/Dockerfile.api -t practice1-api practice1/Exercise1
docker build -f practice1/s1_refactor/Dockerfile.ffmpeg -t practice1-ffmpeg practice1/Exercise2
docker run --rm practice1-ffmpeg -version
docker run --rm -p 127.0.0.1:8000:8000 practice1-api
```

For Exercise 4, stop the Exercise 1 container and run the refactored API locally with Python and FFmpeg on your PATH.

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

Run the existing S1 tests locally with `python -m pytest practice1/s1_refactor/tests` after installing `pytest` and `httpx`.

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
