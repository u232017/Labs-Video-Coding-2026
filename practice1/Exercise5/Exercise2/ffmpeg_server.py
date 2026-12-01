from fastapi import FastAPI, HTTPException
from pathlib import Path
import subprocess

app = FastAPI(title="FFmpeg Service")

DATA_DIR = Path("/data")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/resize")
def resize(filename: str):
    # Only allow filenames, not directory paths.
    if Path(filename).name != filename:
        raise HTTPException(status_code=400, detail="Invalid filename")

    input_file = DATA_DIR / filename
    output_file = DATA_DIR / f"resized_{filename}"

    if not input_file.is_file():
        raise HTTPException(status_code=404, detail="Image not found")

    try:
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i", str(input_file),
                "-vf", "scale=640:480",
                str(output_file)
            ],
            check=True,
            capture_output=True
        )
    except subprocess.CalledProcessError:
        raise HTTPException(
            status_code=500,
            detail="FFmpeg processing failed"
        )

    return {"status": "success", "output": output_file.name}