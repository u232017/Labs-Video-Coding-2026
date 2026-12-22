from collections import deque
import subprocess
from tempfile import TemporaryFile
from threading import Timer
from time import monotonic

import cv2
import numpy as np

from .optical_flow import (
    ANALYSIS_FPS,
    ANALYSIS_HEIGHT,
    ANALYSIS_WIDTH,
    motion_estimator,
    motion_grid,
    render_motion_overlay,
)
from .video_formats import VIDEO_FORMATS
from .video_job import run_media
from .video_metadata import read_video_metadata


def write_optical_flow(input_args, overlay, deadline, grid, progress=None):
    command = [
        *input_args, "-map", "0:V:0", "-an",
        "-vf", f"fps={ANALYSIS_FPS}:start_time=0,scale={ANALYSIS_WIDTH}:{ANALYSIS_HEIGHT}",
        "-c:v", "rawvideo", "-pix_fmt", "gray", "-threads:v", "1", "-f", "rawvideo", "-",
    ]
    frame_size = ANALYSIS_WIDTH * ANALYSIS_HEIGHT
    estimator = motion_estimator()
    with TemporaryFile() as errors, overlay.open("wb") as images:
        with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=errors) as decoder:
            timer = Timer(max(0, deadline - monotonic()), decoder.kill)
            timer.start()
            try:
                # Comparing frames 200 ms apart makes slow camera movement more visible.
                recent = deque(maxlen=2)
                while len(pixels := decoder.stdout.read(frame_size)) == frame_size:
                    if progress:
                        progress.check()
                        progress.frames += 1
                    frame = np.frombuffer(pixels, dtype=np.uint8).reshape(ANALYSIS_HEIGHT, ANALYSIS_WIDTH)
                    canvas = render_motion_overlay(recent[0] if recent else None, frame, grid, estimator)
                    encoded, png = cv2.imencode(".png", canvas, [cv2.IMWRITE_PNG_COMPRESSION, 1])
                    if not encoded:
                        raise OSError("Could not encode the optical flow overlay")
                    images.write(png.tobytes())
                    recent.append(frame)
                    if monotonic() >= deadline:
                        raise subprocess.TimeoutExpired(command, 300)
                status = decoder.wait(timeout=max(0, deadline - monotonic()))
                if monotonic() >= deadline:
                    raise subprocess.TimeoutExpired(command, 300)
                if status:
                    errors.seek(0)
                    raise subprocess.CalledProcessError(status, command, stderr=errors.read())
            finally:
                timer.cancel()
                if decoder.poll() is None:
                    decoder.kill()
            if not recent:
                # Show the grid even if the clip was too short to sample.
                _, png = cv2.imencode(".png", render_motion_overlay(None, None, grid))
                images.write(png.tobytes())


def visualize_motion_vectors(source, output, *, progress=None):
    metadata = read_video_metadata(source)
    if metadata["codec"] != "h264":
        raise ValueError("Expected H.264 video")

    deadline = monotonic() + 300
    input_args = [
        "ffmpeg", "-nostdin", "-v", "error", "-xerror",
        "-protocol_whitelist", "file", "-format_whitelist", VIDEO_FORMATS, "-noautorotate",
    ]
    overlay = output.with_name("flow.pngs")
    width, height = metadata["width"], metadata["height"]
    grid = motion_grid(width, height)
    if progress:
        progress.stage = "motion"
        progress.analysis_fps = ANALYSIS_FPS
    write_optical_flow([*input_args, "-i", str(source.resolve())], overlay, deadline, grid, progress)
    if progress:
        progress.stage = "encode"
    remaining = deadline - monotonic()
    if remaining <= 0:
        raise subprocess.TimeoutExpired("Motion vector visualization", 300)
    filters = (
        f"[1:v]scale={width}:{height}[arrows];"
        "[0:V:0][arrows]overlay,pad=ceil(iw/2)*2:ceil(ih/2)*2[visualization]"
    )
    run_media(
        [
            *input_args, "-i", str(source.resolve()),
            "-f", "image2pipe", "-framerate", str(ANALYSIS_FPS), "-c:v", "png", "-i", str(overlay),
            "-filter_complex", filters, "-map", "[visualization]", "-map", "0:a:0?",
            "-fps_mode:v", "passthrough",
            "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac",
            "-movflags", "+faststart", str(output),
        ],
        progress=progress, timeout=remaining,
    )
