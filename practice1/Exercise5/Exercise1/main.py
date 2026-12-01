from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from pathlib import Path
import httpx
import uuid

app = FastAPI(title="Practice 1 API", version="1.0.0")

DATA_DIR = Path("/data")

# Internal address of the FFmpeg container.
FFMPEG_URL = "http://ffmpeg:8001"


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/resize")
async def resize_image(file: UploadFile = File(...)):

    # Generate a unique filename for each request.
    filename = f"{uuid.uuid4().hex}.jpg"

    input_file = DATA_DIR / filename

    # Save the uploaded image in the shared volume.
    image_data = await file.read()
    input_file.write_bytes(image_data)

    # Ask the FFmpeg container to process the image.
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{FFMPEG_URL}/resize",
                params={"filename": filename},
                timeout=60.0
            )
            response.raise_for_status()

    except httpx.HTTPError:
        raise HTTPException(
            status_code=502,
            detail="FFmpeg service failed"
        )

    output_file = DATA_DIR / f"resized_{filename}"

    # Return the processed image.
    return FileResponse(
        output_file,
        media_type="image/jpeg",
        filename="resized_image.jpg"
    )


