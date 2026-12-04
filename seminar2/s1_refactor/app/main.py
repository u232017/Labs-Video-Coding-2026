from io import BytesIO
from os import getenv
from pathlib import Path
from shutil import copyfileobj
import subprocess
from tempfile import TemporaryDirectory
from typing import Literal

import httpx
from fastapi import FastAPI, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse, RedirectResponse, Response
from PIL import Image
from pydantic import BaseModel, FiniteFloat
from starlette.background import BackgroundTask

from ..services.chroma import change_chroma_sampling
from ..services.codec_comparison import compare_codecs
from ..services.colorTranslator import ColorTranslator
from ..services.mini_jpeg import encode_jpeg
from ..services.resize import image_resize
from ..services.video import change_video_chroma_sampling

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


def request_ffmpeg(worker_url, route, pixels, media_type="image/jpeg", **params):
    with BytesIO() as image:
        pixels.save(image, format="PNG")
        try:
            response = httpx.post(
                f"{worker_url}{route}",
                params=params,
                files={"image": ("input.png", image.getvalue(), "image/png")},
                timeout=60,
                trust_env=False,
            )
            response.raise_for_status()
        except httpx.HTTPError as error:
            raise HTTPException(502, "FFmpeg service could not process the image") from error
    return Response(response.content, media_type=media_type)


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

    if worker_url := getenv("FFMPEG_URL"):
        return request_ffmpeg(worker_url, "/image/resize", pixels, factor=factor, algorithm=algorithm)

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
    if worker_url := getenv("FFMPEG_URL"):
        return request_ffmpeg(worker_url, "/image/chroma", pixels, sampling=sampling)

    with TemporaryDirectory() as directory:
        source = Path(directory) / "input.png"
        output = Path(directory) / "output.jpg"
        pixels.save(source)
        try:
            change_chroma_sampling(source, output, sampling)
        except subprocess.CalledProcessError as error:
            raise HTTPException(500, "FFmpeg could not change chroma sampling") from error
        return Response(output.read_bytes(), media_type="image/jpeg")


@app.post(
    "/video/chroma",
    response_class=FileResponse,
    responses={200: {"content": {"video/mp4": {}}}},
)
def change_video_chroma(video: UploadFile, sampling: Literal["4:4:4", "4:2:2", "4:2:0"]):
    """Re-encode the uploaded video as an MP4 with the requested chroma subsampling."""
    directory = TemporaryDirectory()
    output = Path(directory.name) / "output.mp4"
    download = None
    try:
        if worker_url := getenv("FFMPEG_URL"):
            with httpx.stream(
                "POST", f"{worker_url}/video/chroma",
                params={"sampling": sampling},
                files={"video": ("input", video.file, "application/octet-stream")},
                timeout=310, trust_env=False,
            ) as response:
                if response.status_code in (422, 504):
                    raise HTTPException(response.status_code, "FFmpeg could not convert the video")
                response.raise_for_status()
                with output.open("wb") as file:
                    for chunk in response.iter_bytes():
                        file.write(chunk)
        else:
            source = Path(directory.name) / "input"
            with source.open("wb") as file:
                copyfileobj(video.file, file)
            change_video_chroma_sampling(source, output, sampling)

        download = FileResponse(
            output, media_type="video/mp4", filename="chroma.mp4",
            background=BackgroundTask(directory.cleanup),
        )
        return download
    except subprocess.CalledProcessError as error:
        raise HTTPException(422, "Expected a readable video that FFmpeg can convert") from error
    except (subprocess.TimeoutExpired, httpx.TimeoutException) as error:
        raise HTTPException(504, "Video conversion timed out") from error
    except httpx.HTTPError as error:
        raise HTTPException(502, "FFmpeg service could not process the video") from error
    finally:
        # FileResponse owns cleanup after a successful conversion.
        if download is None:
            directory.cleanup()


@app.post("/jpeg/encode")
def mini_jpeg(image: UploadFile, quality: int = Query(50, ge=1, le=100)):
    """Return the mini-JPEG size in bytes and grayscale PSNR in dB.

    A null PSNR means the reconstruction is exact.
    """
    return encode_jpeg(read_image(image, max_pixels=4_000_000), quality)


@app.post("/image/compare-codecs")
def compare_image_codecs(image: UploadFile, target_size_bytes: int = Query(..., gt=0)):
    """Compare JPEG and JPEG 2000 against a shared size budget in bytes."""
    pixels = read_image(image, max_pixels=4_000_000)
    if worker_url := getenv("FFMPEG_URL"):
        return request_ffmpeg(
            worker_url, "/image/compare-codecs", pixels,
            media_type="application/json", target_size_bytes=target_size_bytes,
        )
    try:
        return compare_codecs(pixels, target_size_bytes)
    except (OSError, subprocess.CalledProcessError, ValueError) as error:
        raise HTTPException(500, "FFmpeg could not compare the codecs") from error
