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
