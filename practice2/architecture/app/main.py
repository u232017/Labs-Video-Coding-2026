import json
from time import monotonic
from contextlib import contextmanager
from functools import partial
from io import BytesIO
from os import getenv
from pathlib import Path
from shutil import copyfileobj
import subprocess
from tempfile import TemporaryDirectory
from threading import BoundedSemaphore, Lock
from typing import Literal
from uuid import UUID, uuid4
from zipfile import ZipFile

import httpx
from fastapi import APIRouter, Depends, FastAPI, Header, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse, RedirectResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image
from pydantic import BaseModel, FiniteFloat
from starlette.background import BackgroundTask

from ..services.color.colorTranslator import ColorTranslator
from ..services.color.effects import ColorEffect, apply_image_effect
from ..services.images.image_chroma import change_chroma_sampling
from ..services.images.image_codec_comparison import compare_codecs
from ..services.images.image_resize import image_resize
from ..services.compression.mini_jpeg import encode_jpeg
from ..services.videos.video_audio_tracks import package_audio_tracks
from ..services.videos.video_chroma import change_video_chroma_sampling
from ..services.videos.video_codec_convert import VideoCodec, convert_video, measure_quality
from ..services.videos.video_histogram import render_yuv_histogram
from ..services.videos.video_gop import encode_video_gop, read_video_gop
from ..services.videos.video_hls import build_stream_ladder
from ..services.videos.video_metadata import probe_metadata, read_video_metadata
from ..services.videos.video_metadata_ai import GeminiVideoMetadata, read_claude_metadata, read_gemini_metadata
from ..services.videos.video_motion_estimation import visualize_motion_vectors
from ..services.videos.video_resolution import resize_video
from ..services.videos.video_ladder import LADDER, build_ladder
from ..services.videos.video_job import ConversionCancelled, VideoJob
from ..services.videos.video_tracks import read_mp4_tracks

app = FastAPI(
    title="Practice 2 Video Coding",
    openapi_tags=[{"name": name} for name in ("Health", "Color", "Images", "JPEG", "Video", "AI Check")],
)
MAX_IMAGE_UPLOAD_BYTES = 64 * 1024 * 1024
MAX_VIDEO_UPLOAD_BYTES = 256 * 1024 * 1024
BIG_BUCK_BUNNY = Path(__file__).resolve().parents[2] / "bbb_mp4" / "BigBuckBunny_320x180.mp4"
VIDEO_OUTPUT_DIR = BIG_BUCK_BUNNY.parents[1] / "video_outputs"
VideoResolution = Literal[
    "160x90", "320x180", "426x240", "640x360", "854x480",
    "1280x720", "1920x1080", "2560x1440", "3840x2160",
]
image_processing_slots = BoundedSemaphore(2)
video_progress = {}
video_progress_lock = Lock()

app.mount("/ui", StaticFiles(directory=Path(__file__).parent / "frontend", html=True), name="frontend")


def reserve_image_processing_slot():
    if not image_processing_slots.acquire(blocking=False):
        raise HTTPException(
            503, "Media processing is busy", headers={"Retry-After": "1"},
        )
    try:
        yield
    finally:
        image_processing_slots.release()


image_routes = APIRouter(dependencies=[Depends(reserve_image_processing_slot)])


@app.get("/", include_in_schema=False)
def home():
    return RedirectResponse("/docs")


class RGB(BaseModel):
    r: FiniteFloat
    g: FiniteFloat
    b: FiniteFloat


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}


@app.post("/color/rgb-to-yuv", tags=["Color"], summary="Practice 1 · Exercise 4 · Convert RGB to YUV")
def rgb_to_yuv(color: RGB):
    y, u, v = ColorTranslator.rgb_to_yuv(color.r, color.g, color.b)
    return {"y": y, "u": u, "v": v}


def read_image(image, max_pixels=20_000_000):
    if image.size is not None and image.size > MAX_IMAGE_UPLOAD_BYTES:
        raise HTTPException(413, "Image file exceeds the upload size limit")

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


@image_routes.post("/images/resize", include_in_schema=False)
@image_routes.post(
    "/image/resize",
    tags=["Images"],
    summary="Practice 1 · Exercise 4 · Resize an image",
    response_class=Response,
    responses=jpeg_response,
)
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


@image_routes.post(
    "/image/chroma",
    tags=["Images"],
    summary="Practice 1 · Exercise 4 · Change image chroma subsampling",
    response_class=Response,
    responses=jpeg_response,
)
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


@image_routes.post(
    "/image/color-effects",
    tags=["Images"],
    summary="Apply a color effect to an image",
    response_class=Response,
    responses={200: {"content": {"image/png": {}}}},
)
def image_color_effect(image: UploadFile, effect: ColorEffect = Query(..., description="original, sepia, black-and-white or negative")):
    """Apply a color effect to an uploaded PNG or JPEG.

    Example: `curl -X POST 'http://localhost:8000/image/color-effects?effect=sepia' -F 'image=@photo.png'`.
    """
    pixels = apply_image_effect(read_image(image), effect)
    output = BytesIO()
    pixels.save(output, format="PNG")
    return Response(output.getvalue(), media_type="image/png")


@image_routes.post("/jpeg/encode", tags=["JPEG"], summary="Practice 1 · Exercise 4 · Encode mini-JPEG")
def mini_jpeg(image: UploadFile, quality: int = Query(50, ge=1, le=100)):
    """Return the mini-JPEG size in bytes and grayscale PSNR in dB.

    A null PSNR means the reconstruction is exact.
    """
    return encode_jpeg(read_image(image, max_pixels=4_000_000), quality)


@image_routes.post("/image/compare-codecs", tags=["Images"], summary="Practice 1 · Exercise 6 · Compare JPEG and JPEG 2000")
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


@app.get("/video/sample", include_in_schema=False)
def sample_video():
    """Use the exact Full HD clip from the mounted BBB folder, without transcoding."""
    folder = Path(getenv("BIG_BUCK_BUNNY_PATH", str(BIG_BUCK_BUNNY))).parent
    sample = folder / "BBB_1080p60_20s.mp4"
    if not sample.is_file():
        raise HTTPException(404, "Place BBB_1080p60_20s.mp4 in practice2/bbb_mp4")
    return FileResponse(sample, media_type="video/mp4")


def process_video_tool(source, output, operation, progress_id, *, quality=False, clip_seconds=None):
    """Run a video operation and return metrics only for tracked browser requests."""
    if progress_id is None and not quality:
        operation()
        return {}
    with report_video_progress(progress_id or uuid4(), source, output.parent) as job:
        if clip_seconds:
            job.duration = min(job.duration or clip_seconds, clip_seconds)
        start = monotonic()
        operation(progress=job)
        seconds = monotonic() - start
        job.check()
        info = read_video_metadata(output)
        job.metrics.update(width=info["width"], height=info["height"], fps=info["fps"],
                           bitrate=info["bitrate_bps"], seconds=round(seconds, 3))
        if quality:
            job.metrics["vmaf"] = measure_quality(source, output, job)
        return {"X-Video-Metrics": json.dumps(job.metrics)}


@app.post(
    "/video/resolution",
    tags=["Video"],
    summary="Seminar 2 · Exercise 2 · Resize a video",
    dependencies=[Depends(reserve_image_processing_slot)],
    response_class=FileResponse,
    responses={200: {"content": {"video/mp4": {}}}},
)
def video_resolution(
    progress_id: UUID | None = Header(None, alias="X-Progress-Id", include_in_schema=False),
    quality: bool = Header(False, alias="X-Measure-VMAF", include_in_schema=False),
    resolution: VideoResolution | None = Query(None, description="Output size. Defaults to 640x360."),
    effect: ColorEffect = Query("original", description="Color effect: original, sepia, black-and-white or negative."),
    video: UploadFile | None = None,
    bitrate: int | None = Query(None, ge=1, le=100_000, description="Target video bitrate in kb/s (e.g. 2800). Leave blank for automatic quality."),
    width: int | None = Query(None, ge=2, le=3840, multiple_of=2, include_in_schema=False),
    height: int | None = Query(None, ge=2, le=2160, multiple_of=2, include_in_schema=False),
):
    """Resize an uploaded MP4, MOV, MKV or WebM, or use Big Buck Bunny by default."""
    if width is None and height is None:
        width, height = map(int, (resolution or "640x360").split("x"))
    elif resolution is not None or width is None or height is None:
        raise HTTPException(422, "Choose a resolution or specify both width and height")

    if video is not None and video.size is not None and video.size > MAX_VIDEO_UPLOAD_BYTES:
        raise HTTPException(413, "Video file exceeds the upload size limit")

    source = Path(getenv("BIG_BUCK_BUNNY_PATH", str(BIG_BUCK_BUNNY)))
    if video is None and not source.is_file():
        raise HTTPException(503, "Big Buck Bunny source video is unavailable")

    def _ensure_within_base(base_dir: Path, candidate: Path) -> Path:
        resolved_base = base_dir.resolve()
        resolved_candidate = candidate.resolve()
        try:
            resolved_candidate.relative_to(resolved_base)
        except ValueError as error:
            raise HTTPException(400, "Invalid output path") from error
        return resolved_candidate

    name = "BigBuckBunny" if video is None else "video"
    download_filename = f"{name}_{width}x{height}.mp4"
    internal_filename = f"video_{uuid4().hex}.mp4"
    output_dir = Path(getenv("VIDEO_OUTPUT_DIR", str(VIDEO_OUTPUT_DIR))).resolve()
    output_candidate = output_dir / internal_filename
    output = _ensure_within_base(output_dir, output_candidate)
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=output_dir) as directory:
            if video is not None:
                source = Path(directory) / "input"
                with source.open("wb") as file:
                    copyfileobj(video.file, file)

            converted = Path(directory) / internal_filename
            resize = partial(
                resize_video, source, converted, width, height, copy_audio=video is None, bitrate=bitrate, effect=effect,
            )
            headers = process_video_tool(source, converted, resize, progress_id, quality=quality)
            converted.replace(output)
    except subprocess.TimeoutExpired as error:
        raise HTTPException(504, "Video conversion timed out") from error
    except subprocess.CalledProcessError as error:
        if video is not None:
            raise HTTPException(422, "FFmpeg could not process the uploaded video") from error
        raise HTTPException(500, "FFmpeg could not resize the video") from error
    except OSError as error:
        raise HTTPException(500, "FFmpeg could not resize the video") from error

    return FileResponse(output, media_type="video/mp4", filename=download_filename, headers=headers)


@app.post(
    "/video/chroma",
    tags=["Video"],
    summary="Seminar 2 · Exercise 3 · Change video chroma subsampling",
    dependencies=[Depends(reserve_image_processing_slot)],
    response_class=FileResponse,
    responses={200: {"content": {"video/mp4": {}}}},
)
def change_video_chroma(
    video: UploadFile, sampling: Literal["4:4:4", "4:2:2", "4:2:0"],
    progress_id: UUID | None = Header(None, alias="X-Progress-Id", include_in_schema=False),
    quality: bool = Header(False, alias="X-Measure-VMAF", include_in_schema=False),
):
    """Re-encode the uploaded video as an MP4 with the requested chroma subsampling."""
    if video.size is not None and video.size > MAX_VIDEO_UPLOAD_BYTES:
        raise HTTPException(413, "Video file exceeds the upload size limit")

    directory = TemporaryDirectory()
    output = Path(directory.name) / "output.mp4"
    download = None
    try:
        headers = {}
        if not progress_id and not quality and (worker_url := getenv("FFMPEG_URL")):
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
            headers = process_video_tool(
                source, output, partial(change_video_chroma_sampling, source, output, sampling), progress_id, quality=quality,
            )

        download = FileResponse(
            output, media_type="video/mp4", filename="chroma.mp4",
            headers=headers, background=BackgroundTask(directory.cleanup),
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


def inspect_uploaded_metadata(video, route, reader, *, params=None):
    if video.size is not None and video.size > MAX_VIDEO_UPLOAD_BYTES:
        raise HTTPException(413, "Video file exceeds the upload size limit")

    try:
        if worker_url := getenv("FFMPEG_URL"):
            response = httpx.post(
                f"{worker_url}{route}",
                params=params,
                files={"video": (video.filename or "input", video.file, "application/octet-stream")},
                timeout=40, trust_env=False,
            )
            if response.status_code in (413, 422, 503, 504):
                return Response(response.content, status_code=response.status_code, media_type="application/json")
            response.raise_for_status()
            return Response(response.content, media_type="application/json")

        with TemporaryDirectory() as directory:
            source = Path(directory) / "input"
            with source.open("wb") as file:
                copyfileobj(video.file, file)
            return reader(source)
    except (subprocess.CalledProcessError, ValueError) as error:
        raise HTTPException(422, "Expected a readable file with a video stream") from error
    except (subprocess.TimeoutExpired, httpx.TimeoutException) as error:
        raise HTTPException(504, "Video metadata lookup timed out") from error
    except httpx.HTTPError as error:
        raise HTTPException(502, "FFmpeg service could not read video metadata") from error
    except OSError as error:
        raise HTTPException(500, "Could not read video metadata") from error


@app.post(
    "/video/metadata",
    tags=["Video"],
    summary="Seminar 2 · Exercise 4 · Read video metadata",
    dependencies=[Depends(reserve_image_processing_slot)],
)
def video_metadata(video: UploadFile):
    """Return metadata for the first video stream, with null for unavailable values."""
    return inspect_uploaded_metadata(video, "/video/metadata", read_video_metadata)


@app.post(
    "/video/audio-tracks",
    tags=["Video"],
    summary="Seminar 2 · Exercise 5 · Package three audio tracks",
    dependencies=[Depends(reserve_image_processing_slot)],
    response_class=FileResponse,
    responses={200: {"content": {"application/zip": {}}}},
)
def video_audio_tracks(
    video: UploadFile,
    progress_id: UUID | None = Header(None, alias="X-Progress-Id", include_in_schema=False),
):
    """Download a 20-second MP4 with AAC, MP3, and AC-3 tracks and its FFprobe report."""
    if video.size is not None and video.size > MAX_VIDEO_UPLOAD_BYTES:
        raise HTTPException(413, "Video file exceeds the upload size limit")

    directory = TemporaryDirectory()
    source = Path(directory.name) / "input"
    output = Path(directory.name) / "video_20s.mp4"
    report = output.with_suffix(".ffprobe.json")
    archive = output.with_suffix(".zip")
    download = None
    try:
        with source.open("wb") as file:
            copyfileobj(video.file, file)
        headers = process_video_tool(
            source, output, partial(package_audio_tracks, source, output, report), progress_id, clip_seconds=20,
        )
        with ZipFile(archive, "w") as bundle:
            bundle.write(output, output.name)
            bundle.write(report, report.name)
        download = FileResponse(
            archive, media_type="application/zip", filename=archive.name,
            headers=headers, background=BackgroundTask(directory.cleanup),
        )
        return download
    except subprocess.TimeoutExpired as error:
        raise HTTPException(504, "Video packaging timed out") from error
    except (ValueError, subprocess.CalledProcessError) as error:
        raise HTTPException(422, "Expected a readable video with audio and at least 20 seconds of footage") from error
    except OSError as error:
        raise HTTPException(500, "Could not package or inspect the video clip") from error
    finally:
        if download is None:
            directory.cleanup()


@app.post(
    "/video/tracks", tags=["Video"],
    summary="Seminar 2 · Exercise 6 · Inspect MP4 tracks",
    dependencies=[Depends(reserve_image_processing_slot)],
)
def video_tracks(video: UploadFile):
    """Return the track count, type, and codec for an uploaded MP4."""
    if video.size is not None and video.size > MAX_VIDEO_UPLOAD_BYTES:
        raise HTTPException(413, "Video file exceeds the upload size limit")

    try:
        with TemporaryDirectory() as directory:
            source = Path(directory) / "input"
            with source.open("wb") as file:
                copyfileobj(video.file, file)
            return read_mp4_tracks(source)
    except subprocess.CalledProcessError as error:
        raise HTTPException(422, "Expected a readable MP4 file") from error
    except subprocess.TimeoutExpired as error:
        raise HTTPException(504, "Video track lookup timed out") from error
    except OSError as error:
        raise HTTPException(500, "Could not read video tracks") from error


@app.post(
    "/video/motion-vectors",
    tags=["Video"],
    summary="Seminar 2 · Exercise 7 · Show macroblocks and motion vectors",
    dependencies=[Depends(reserve_image_processing_slot)],
    response_class=FileResponse,
    responses={200: {"content": {"video/mp4": {}}}},
)
def video_motion_vectors(
    video: UploadFile,
    progress_id: UUID | None = Header(None, alias="X-Progress-Id", include_in_schema=False),
):
    """Return an MP4 with macroblock outlines and optical-flow arrows.

    Arrows start at grid cell centers. Yellow shows scene motion, and cyan shows local motion.
    """
    if video.size is not None and video.size > MAX_VIDEO_UPLOAD_BYTES:
        raise HTTPException(413, "Video file exceeds the upload size limit")

    directory = TemporaryDirectory()
    source = Path(directory.name) / "input"
    output = Path(directory.name) / "motion_vectors.mp4"
    download = None
    try:
        with source.open("wb") as file:
            copyfileobj(video.file, file)
        headers = process_video_tool(
            source, output, partial(visualize_motion_vectors, source, output), progress_id,
        )
        download = FileResponse(
            output,
            media_type="video/mp4",
            filename=output.name,
            headers=headers, background=BackgroundTask(directory.cleanup),
        )
        return download
    except (ValueError, subprocess.CalledProcessError) as error:
        raise HTTPException(422, "Expected a readable H.264 video") from error
    except subprocess.TimeoutExpired as error:
        raise HTTPException(504, "Motion vector visualization timed out") from error
    except OSError as error:
        raise HTTPException(500, "Could not create the motion vector visualization") from error
    finally:
        if download is None:
            directory.cleanup()


@app.post(
    "/video/yuv-histogram",
    tags=["Video"],
    summary="Seminar 2 · Exercise 8 · Render a YUV histogram",
    dependencies=[Depends(reserve_image_processing_slot)],
    response_class=FileResponse,
    responses={200: {"content": {"video/mp4": {}}}},
)
def video_yuv_histogram(
    video: UploadFile,
    progress_id: UUID | None = Header(None, alias="X-Progress-Id", include_in_schema=False),
):
    """Return an MP4 with side-by-side Y, U, and V histograms for each frame."""
    if video.size is not None and video.size > MAX_VIDEO_UPLOAD_BYTES:
        raise HTTPException(413, "Video file exceeds the upload size limit")

    directory = TemporaryDirectory()
    source = Path(directory.name) / "input"
    output = Path(directory.name) / "yuv_histogram.mp4"
    download = None
    try:
        with source.open("wb") as file:
            copyfileobj(video.file, file)
        headers = process_video_tool(
            source, output, partial(render_yuv_histogram, source, output), progress_id,
        )
        download = FileResponse(
            output,
            media_type="video/mp4",
            filename=output.name,
            headers=headers, background=BackgroundTask(directory.cleanup),
        )
        return download
    except subprocess.TimeoutExpired as error:
        raise HTTPException(504, "YUV histogram conversion timed out") from error
    except subprocess.CalledProcessError as error:
        raise HTTPException(422, "Expected a readable file with a video stream") from error
    except OSError as error:
        raise HTTPException(500, "Could not render the YUV histogram") from error
    finally:
        if download is None:
            directory.cleanup()


@app.post(
    "/video/gop",
    tags=["Video"],
    summary="Seminar 2 · Exercise 9 · Inspect video frame types and sizes",
    dependencies=[Depends(reserve_image_processing_slot)],
)
def video_gop(
    video: UploadFile,
    progress_id: UUID | None = Header(None, alias="X-Progress-Id", include_in_schema=False),
    g: int | None = Query(None, ge=1, le=2_147_483_647, description="Maximum GOP length in frames (default when encoding: 48)."),
    bf: int | None = Query(None, ge=0, le=16, description="Maximum consecutive B-frames (default when encoding: 3)."),
):
    """Inspect the upload as-is, or re-encode with H.264 when g or bf is supplied."""
    if video.size is not None and video.size > MAX_VIDEO_UPLOAD_BYTES:
        raise HTTPException(413, "Video file exceeds the upload size limit")

    try:
        with TemporaryDirectory() as directory:
            source = Path(directory) / "input"
            with source.open("wb") as file:
                copyfileobj(video.file, file)
            if g is None and bf is None:
                return read_video_gop(source)

            g = 48 if g is None else g
            bf = 3 if bf is None else bf
            output = Path(directory) / "encoded.mp4"
            with report_video_progress(progress_id, source) as job:
                encode_video_gop(source, output, g, bf, progress=job)
            return {"g": g, "bf": bf, **read_video_gop(output)}
    except (subprocess.CalledProcessError, ValueError) as error:
        raise HTTPException(422, "Expected a readable file with video frames") from error
    except subprocess.TimeoutExpired as error:
        raise HTTPException(504, "Video encoding or frame lookup timed out") from error
    except OSError as error:
        raise HTTPException(500, "Could not read video frames") from error


@app.post(
    "/video/codec-convert",
    tags=["Video"],
    summary="Practice 2 · Exercise 2 · Codec Convert",
    dependencies=[Depends(reserve_image_processing_slot)],
    response_class=FileResponse,
    responses={200: {"content": {"video/webm": {}, "video/mp4": {}}}},
)
def video_convert(
    video: UploadFile,
    codec: VideoCodec = Query(..., description="Target video codec"),
    progress_id: UUID | None = Header(None, alias="X-Progress-Id"),
    quality: bool = Header(False, alias="X-Measure-VMAF"),
):
    """Download WebM for VP8, VP9 or AV1, or MP4 for H.265 or AV1 Speedrun. Include the first audio track if present."""
    if quality and progress_id is None:
        progress_id = uuid4()
    return video_download(video, partial(convert_video, codec=codec, quality=quality), progress_id=progress_id)


@app.post(
    "/video/color-effects",
    tags=["Video"],
    summary="Apply a color effect while converting a video",
    dependencies=[Depends(reserve_image_processing_slot)],
    response_class=FileResponse,
    responses={200: {"content": {"video/webm": {}, "video/mp4": {}}}},
)
def video_color_effect(
    video: UploadFile,
    effect: ColorEffect = Query(..., description="original, sepia, black-and-white or negative"),
    codec: VideoCodec = Query("VP8", description="Output video codec; controls the output container and audio codec."),
    progress_id: UUID | None = Header(None, alias="X-Progress-Id"),
    quality: bool = Header(False, alias="X-Measure-VMAF"),
):
    """Apply the effect to every frame, retaining the source resolution and selected output format.

    Example: `curl -X POST 'http://localhost:8000/video/color-effects?effect=sepia&codec=VP8' -F 'video=@clip.mp4' -o sepia.webm`.
    For images, use `POST /image/color-effects?effect=sepia` with the multipart field `image`.
    """
    if quality and progress_id is None:
        progress_id = uuid4()
    return video_download(
        video, partial(convert_video, codec=codec, effect=effect, quality=quality), progress_id=progress_id,
    )


@app.post(
    "/video/encoding-ladder",
    tags=["Video"],
    summary="Practice 2 · Exercise 4 · Encoding Ladder",
    dependencies=[Depends(reserve_image_processing_slot)],
    response_class=FileResponse,
    responses={200: {"content": {"application/zip": {}}}},
)
def encoding_ladder(
    video: UploadFile,
    progress_id: UUID | None = Header(None, alias="X-Progress-Id", include_in_schema=False),
):
    """Upload one video and download four H.264 MP4 files in a ZIP.

    Video targets: 1080p at 5000, 720p at 2800, 480p at 1400 and 360p at 700 kb/s.
    Smaller sources are upscaled. The first audio track is encoded as AAC if present.
    """
    return video_download(video, build_ladder, media_type="application/zip", progress_id=progress_id)


@contextmanager
def report_video_progress(progress_id, source, directory=None):
    if progress_id is None:
        yield None
        return

    report = probe_metadata(source, "-show_entries", "format=duration")
    try:
        duration = float(report.get("format", {}).get("duration"))
    except (TypeError, ValueError):
        duration = None
    progress = VideoJob((directory or source.parent) / "progress.txt", duration)
    with video_progress_lock:
        if progress_id in video_progress:
            raise HTTPException(409, "This progress ID is already in use")
        video_progress[progress_id] = progress
    try:
        yield progress
        progress.check()
    except ConversionCancelled as error:
        raise HTTPException(409, "Conversion cancelled") from error
    finally:
        with video_progress_lock:
            video_progress.pop(progress_id, None)


@app.get("/video/progress/{progress_id}", include_in_schema=False)
def get_video_progress(progress_id: UUID):
    with video_progress_lock:
        job = video_progress.get(progress_id)
    if job is None:
        raise HTTPException(404, "No active video conversion")

    return job.snapshot()


@app.delete("/video/progress/{progress_id}", include_in_schema=False)
def cancel_conversion(progress_id: UUID):
    with video_progress_lock:
        job = video_progress.get(progress_id)
        if job is None:
            raise HTTPException(404, "No active video conversion")
        job.cancel.set()
    return {"cancelled": True}


def video_download(video, convert, media_type=None, progress_id=None):
    if video.size is not None and video.size > MAX_VIDEO_UPLOAD_BYTES:
        raise HTTPException(413, "Video file exceeds the upload size limit")

    directory = TemporaryDirectory()
    download = None
    try:
        source = Path(directory.name) / "input"
        with source.open("wb") as file:
            copyfileobj(video.file, file)
        with report_video_progress(progress_id, source) as progress:
            output = convert(source, source.parent, progress=progress) if progress else convert(source, source.parent)
        download = FileResponse(
            output, headers={"X-Video-Metrics": json.dumps(progress.metrics)} if progress else None,
            filename=output.name, media_type=media_type or f"video/{output.suffix[1:]}",
            background=BackgroundTask(directory.cleanup),
        )
        return download
    except (subprocess.CalledProcessError, ValueError) as error:
        raise HTTPException(422, "Could not convert the uploaded video") from error
    except subprocess.TimeoutExpired as error:
        raise HTTPException(504, "Video conversion timed out") from error
    except OSError as error:
        raise HTTPException(500, "Video conversion unavailable") from error
    finally:
        if download is None:
            directory.cleanup()


def stream_output_dir():
    return Path(getenv("VIDEO_OUTPUT_DIR", str(VIDEO_OUTPUT_DIR))).resolve() / "hls6"


@app.post(
    "/video/encoding-ladder/stream",
    tags=["Video"],
    summary="Practice 2 · Exercise 6 · Encode and stream an adaptive ladder",
    dependencies=[Depends(reserve_image_processing_slot)],
)
def encoding_ladder_stream(
    video: UploadFile, progress_id: UUID | None = Header(None, alias="X-Progress-Id"),
):
    """Build the existing encoding ladder, package it as HLS, and return playback and download URLs."""
    if video.size is not None and video.size > MAX_VIDEO_UPLOAD_BYTES:
        raise HTTPException(413, "Video file exceeds the upload size limit")
    stream_id = uuid4().hex
    root = stream_output_dir()
    try:
        root.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=root) as temporary:
            source = Path(temporary) / "input"
            with source.open("wb") as file:
                copyfileobj(video.file, file)
            output = Path(temporary) / "stream"
            output.mkdir()
            with report_video_progress(progress_id, source) as progress:
                build_stream_ladder(source, output, progress=progress)
            output.rename(root / stream_id)
    except (subprocess.CalledProcessError, ValueError) as error:
        raise HTTPException(422, "Could not create an HLS ladder from the uploaded video") from error
    except subprocess.TimeoutExpired as error:
        raise HTTPException(504, "Video encoding or HLS packaging timed out") from error
    except OSError as error:
        raise HTTPException(500, "Could not save the HLS ladder") from error

    return {
        "playlist_url": f"/streams/{stream_id}/master.m3u8",
        "download_url": f"/streams/{stream_id}/encoding-ladder.zip",
    }


@app.get("/streams/{stream_id}/{asset:path}", include_in_schema=False)
def get_stream_asset(stream_id: UUID, asset: str):
    directory = (stream_output_dir() / stream_id.hex).resolve()
    ladder_mp4_assets = {f"{height}p.mp4" for _, height, _ in LADDER}

    asset_path = Path(asset)
    if asset_path.is_absolute() or ".." in asset_path.parts:
        raise HTTPException(404, "Stream asset not found")

    if asset in ladder_mp4_assets:
        archive = directory / "encoding-ladder.zip"
        if not archive.is_file():
            raise HTTPException(404, "Stream asset not found")

        def chunks():
            with ZipFile(archive) as bundle, bundle.open(asset) as media:
                yield from iter(lambda: media.read(1024 * 512), b"")

        return StreamingResponse(chunks(), media_type="video/mp4", headers={
            "Content-Disposition": f'attachment; filename="{asset}"',
        })

    if "/" in asset or "\\" in asset:
        raise HTTPException(404, "Stream asset not found")

    allowed_named_assets = {"master.m3u8", "encoding-ladder.zip"}
    if asset not in allowed_named_assets and not asset.endswith(".ts"):
        raise HTTPException(404, "Stream asset not found")

    safe_name = Path(asset).name
    if safe_name != asset or safe_name in {"", ".", ".."}:
        raise HTTPException(404, "Stream asset not found")

    target = (directory / safe_name).resolve()
    if not target.is_relative_to(directory):
        raise HTTPException(404, "Stream asset not found")

    media_types = {
        ".m3u8": "application/vnd.apple.mpegurl",
        ".ts": "video/mp2t",
        ".zip": "application/zip",
    }
    if target.suffix not in media_types or not target.is_file():
        raise HTTPException(404, "Stream asset not found")
    return FileResponse(
        target, media_type=media_types[target.suffix],
        filename=target.name if target.suffix == ".zip" else None,
    )


@app.post(
    "/ai-check/video/metadata/gemini",
    tags=["AI Check"],
    summary="Seminar 2 · Exercise 10 · Gemini 4 Neon",
    dependencies=[Depends(reserve_image_processing_slot)],
    response_model=GeminiVideoMetadata,
)
def gemini_video_metadata(video: UploadFile):
    """Return a flat summary of the first video stream, including the upload filename."""
    return inspect_uploaded_metadata(
        video, "/ai-check/video/metadata/gemini",
        partial(read_gemini_metadata, filename=video.filename or "input"),
    )


@app.post(
    "/ai-check/video/metadata/claude",
    tags=["AI Check"],
    summary="Seminar 2 · Exercise 10 · Claude Sonnet 5.5",
    dependencies=[Depends(reserve_image_processing_slot)],
)
def claude_video_metadata(video: UploadFile, raw: bool = False):
    """Return container, video, and audio metadata. Set raw=true for FFprobe's full report."""
    return inspect_uploaded_metadata(
        video, "/ai-check/video/metadata/claude",
        partial(read_claude_metadata, filename=video.filename or "input", raw=raw),
        params={"raw": raw},
    )


app.include_router(image_routes)
