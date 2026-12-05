from collections import deque
from fractions import Fraction
import json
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


VIDEO_FORMATS = "mov,matroska,avi,mpeg,mpegts,flv,ogg,asf"


def read_mp4_tracks(source):
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-protocol_whitelist", "file",
            "-format_whitelist", "mov", "-show_entries",
            "stream=index,codec_type,codec_name", "-of", "json", str(source),
        ],
        check=True, capture_output=True, timeout=30,
    )
    tracks = [
        {"index": stream["index"], "type": stream.get("codec_type"), "codec": stream.get("codec_name")}
        for stream in json.loads(result.stdout).get("streams", [])
    ]
    return {"track_count": len(tracks), "tracks": tracks}


def read_video_metadata(source):
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-protocol_whitelist", "file",
            "-format_whitelist", VIDEO_FORMATS, "-select_streams", "V:0",
            "-show_entries",
            "stream=codec_name,profile,level,width,height,bit_rate,avg_frame_rate,pix_fmt,duration"
            ":format=bit_rate,duration",
            "-of", "json", str(source),
        ],
        check=True, capture_output=True, timeout=30,
    )
    metadata = json.loads(result.stdout)
    if not metadata.get("streams"):
        raise ValueError("No video stream found")

    stream = metadata["streams"][0]
    container = metadata.get("format", {})
    frame_rate = stream.get("avg_frame_rate")
    duration = stream.get("duration", container.get("duration"))
    return {
        "codec": stream.get("codec_name"),
        "profile": stream.get("profile"),
        "level": stream.get("level"),
        "width": stream.get("width"),
        "height": stream.get("height"),
        "bitrate_bps": int(stream["bit_rate"]) if "bit_rate" in stream else None,
        "container_bitrate_bps": int(container["bit_rate"]) if "bit_rate" in container else None,
        "fps": float(Fraction(frame_rate)) if frame_rate not in (None, "0/0") else None,
        "pix_fmt": stream.get("pix_fmt"),
        "duration_seconds": float(duration) if duration is not None else None,
    }


def change_video_chroma_sampling(source, output, sampling):
    pixel_format = f"yuv{sampling.replace(':', '')}p"
    command = [
        "ffmpeg", "-nostdin", "-v", "error", "-xerror",
        "-protocol_whitelist", "file",
        "-format_whitelist", VIDEO_FORMATS,
        "-i", str(source),
        "-map", "0:V:0", "-map", "0:a:0?", "-c:v", "libx264",
        "-pix_fmt", pixel_format, "-c:a", "aac", "-movflags", "+faststart",
    ]
    # Subsampled H.264 requires dimensions aligned to its chroma grid.
    width = "ceil(iw/2)*2" if sampling != "4:4:4" else "iw"
    height = "ceil(ih/2)*2" if sampling == "4:2:0" else "ih"
    command.extend([
        "-vf", f"format={pixel_format},pad={width}:{height}",
        str(output),
    ])
    subprocess.run(command, check=True, capture_output=True, timeout=300)


def write_optical_flow(input_args, overlay, deadline, grid):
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


def visualize_motion_vectors(source, output):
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
    write_optical_flow([*input_args, "-i", str(source.resolve())], overlay, deadline, grid)
    remaining = deadline - monotonic()
    if remaining <= 0:
        raise subprocess.TimeoutExpired("Motion vector visualization", 300)
    filters = (
        f"[1:v]scale={width}:{height}[arrows];"
        "[0:V:0][arrows]overlay,pad=ceil(iw/2)*2:ceil(ih/2)*2[visualization]"
    )
    subprocess.run(
        [
            *input_args, "-i", str(source.resolve()),
            "-f", "image2pipe", "-framerate", str(ANALYSIS_FPS), "-c:v", "png", "-i", str(overlay),
            "-filter_complex", filters, "-map", "[visualization]", "-map", "0:a:0?",
            "-fps_mode:v", "passthrough",
            "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac",
            "-movflags", "+faststart", str(output),
        ],
        check=True, capture_output=True, timeout=remaining,
    )


def package_audio_tracks(source, output, report):
    subprocess.run(
        [
            "ffmpeg", "-nostdin", "-v", "error", "-xerror",
            "-protocol_whitelist", "file", "-format_whitelist", VIDEO_FORMATS,
            "-i", str(source), "-t", "20",
            "-map", "0:V:0", "-map", "0:a:0", "-map", "0:a:0", "-map", "0:a:0",
            "-map_chapters", "-1", "-map_metadata", "-1", "-write_tmcd", "0",
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-c:a:0", "aac", "-ac:a:0", "1", "-b:a:0", "96k",
            "-c:a:1", "libmp3lame", "-ac:a:1", "2", "-b:a:1", "64k",
            "-c:a:2", "ac3", "-b:a:2", "384k",
            "-movflags", "+faststart", str(output),
        ],
        check=True, capture_output=True, timeout=300,
    )
    with report.open("wb") as file:
        subprocess.run(
            ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", output.name],
            cwd=output.parent, stdout=file, stderr=subprocess.PIPE, check=True, timeout=30,
        )
    metadata = json.loads(report.read_bytes())
    video_stream = metadata["streams"][0]
    duration = float(video_stream.get("duration", 0))
    frame_rate = Fraction(video_stream["avg_frame_rate"])
    if not frame_rate or duration + min(1 / frame_rate, 0.05) < 20:
        raise ValueError("Video is shorter than 20 seconds")
