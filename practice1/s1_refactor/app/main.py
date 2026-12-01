from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from typing import Literal

from fastapi import FastAPI, HTTPException, Query, UploadFile
from fastapi.responses import RedirectResponse, Response
from PIL import Image
from pydantic import BaseModel, FiniteFloat

from ..services.chroma import change_chroma_sampling
from ..services.colorTranslator import ColorTranslator
from ..services.mini_jpeg import encode_jpeg
from ..services.resize import image_resize

app = FastAPI(title="Practice 1 Video Coding")


@app.get("/", include_in_schema=False)
def home():
    return RedirectResponse("/docs")


class RGB(BaseModel):
    r: FiniteFloat
    g: FiniteFloat
    b: FiniteFloat


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/color/rgb-to-yuv")
def rgb_to_yuv(color: RGB):
    y, u, v = ColorTranslator.rgb_to_yuv(color.r, color.g, color.b)
    return {"y": y, "u": u, "v": v}


def read_image(image, max_pixels=20_000_000):
    try:
        with Image.open(image.file, formats=["PNG", "JPEG"]) as pixels:
            if pixels.width * pixels.height > max_pixels:
                raise HTTPException(422, "Unsupported image dimensions")
            return pixels.convert("RGB")
    except (OSError, Image.DecompressionBombError) as error:
        raise HTTPException(422, "Expected a readable PNG or JPEG") from error


jpeg_response = {200: {"content": {"image/jpeg": {}}}}


@app.post("/images/resize", include_in_schema=False)
@app.post("/image/resize", response_class=Response, responses=jpeg_response)
def resize_image(
    image: UploadFile,
    factor: Literal["2", "4", "8"],
    algorithm: Literal["", "bilinear", "bicubic", "lanczos", "neighbor"] = "",
):
    pixels = read_image(image)
    if min(pixels.size) < int(factor):
        raise HTTPException(422, "Unsupported image dimensions")

    with TemporaryDirectory() as directory:
        source = Path(directory) / "input.png"
        output = Path(directory) / "output.jpg"
        pixels.save(source)
        try:
            image_resize(int(factor), source, algorithm, output=output)
        except subprocess.CalledProcessError as error:
            raise HTTPException(500, "FFmpeg could not resize the image") from error
        return Response(output.read_bytes(), media_type="image/jpeg")


@app.post("/image/chroma", response_class=Response, responses=jpeg_response)
def change_chroma(image: UploadFile, sampling: Literal["4:4:4", "4:2:2", "4:2:0"]):
    pixels = read_image(image)
    with TemporaryDirectory() as directory:
        source = Path(directory) / "input.png"
        output = Path(directory) / "output.jpg"
        pixels.save(source)
        try:
            change_chroma_sampling(source, output, sampling)
        except subprocess.CalledProcessError as error:
            raise HTTPException(500, "FFmpeg could not change chroma sampling") from error
        return Response(output.read_bytes(), media_type="image/jpeg")


@app.post("/jpeg/encode")
def mini_jpeg(image: UploadFile, quality: int = Query(50, ge=1, le=100)):
    """Return the mini-JPEG size in bytes and grayscale PSNR in dB.

    A null PSNR means the reconstruction is exact.
    """
    return encode_jpeg(read_image(image, max_pixels=4_000_000), quality)
