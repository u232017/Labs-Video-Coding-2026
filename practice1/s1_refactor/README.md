# Practice 1 S1 refactor

- `app/` serves health, RGB-to-YUV conversion, and image resizing with FastAPI.
- `services/` holds the S1 color, FFmpeg, DCT, DWT, zigzag, and run-length code.
- `tests/` runs the 52 S1 cases against the extracted services and exercises the resize API with FFmpeg.

Run the test container from the repository root.

```powershell
docker compose -f practice1/s1_refactor/compose.yaml --profile test run --build --rm tests
```

Start the API container and open [Swagger UI](http://localhost:8000/docs).
The resize endpoint accepts a JPEG or PNG upload and returns a JPEG.

```powershell
docker compose -f practice1/s1_refactor/compose.yaml up --build api
```
