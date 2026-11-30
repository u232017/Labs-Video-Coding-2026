from pathlib import Path
from subprocess import CalledProcessError
from tempfile import TemporaryDirectory
from typing import Literal

from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.responses import Response
from PIL import Image
from pydantic import BaseModel

from ..services.colorTranslator import ColorTranslator
from ..services.resize import image_resize

app = FastAPI(title="Practice 1 Video Coding")


class RGB(BaseModel):
    r: float
    g: float
    b: float


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/color/rgb-to-yuv")
def rgb_to_yuv(color: RGB):
    y, u, v = ColorTranslator.rgb_to_yuv(color.r, color.g, color.b)
    return {"y": y, "u": u, "v": v}


@app.post("/images/resize", response_class=Response, responses={200: {"content": {"image/jpeg": {}}}})
def resize_image(
    image: UploadFile,
    factor: Literal["2", "4", "8"],
    algorithm: Literal["", "bilinear", "bicubic", "lanczos", "neighbor"] = "",
):
    with TemporaryDirectory() as directory:
        source = Path(directory) / "input.png"
        output = Path(directory) / "output.jpg"
        try:
            with Image.open(image.file, formats=["PNG", "JPEG"]) as pixels:
                if min(pixels.size) < int(factor) or pixels.width * pixels.height > 20_000_000:
                    raise HTTPException(422, "Unsupported image dimensions")
                pixels.convert("RGB").save(source)
        except (OSError, Image.DecompressionBombError) as error:
            raise HTTPException(422, "Expected a readable PNG or JPEG") from error

        try:
            image_resize(int(factor), source, algorithm, output=output)
        except CalledProcessError as error:
            raise HTTPException(500, "FFmpeg could not resize the image") from error
        return Response(output.read_bytes(), media_type="image/jpeg")
