from fractions import Fraction
from math import isfinite

from pydantic import BaseModel

from .video_metadata import probe_metadata


class GeminiVideoMetadata(BaseModel):
    filename: str
    codec: str | None = None
    profile: str | None = None
    level: int | None = None
    bitrate_bps: int | None = None
    fps: float | None = None
    pix_fmt: str | None = None
    duration_sec: float | None = None
    width: int | None = None
    height: int | None = None


def optional_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def optional_float(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if isfinite(number) else None


def parse_fps(rate):
    try:
        return round(float(Fraction(rate)), 3)
    except (TypeError, ValueError, ZeroDivisionError, OverflowError):
        return None


def first_video_stream(streams):
    for stream in streams:
        if stream.get("codec_type") == "video" and not stream.get("disposition", {}).get("attached_pic"):
            return stream
    raise ValueError("No video stream found")


def read_gemini_metadata(source, *, filename):
    probe = probe_metadata(source, "-show_format", "-show_streams")
    video = first_video_stream(probe.get("streams", []))
    container = probe.get("format", {})
    bitrate = optional_int(video.get("bit_rate"))
    if bitrate is None:
        bitrate = optional_int(container.get("bit_rate"))
    duration = optional_float(video.get("duration"))
    if duration is None:
        duration = optional_float(container.get("duration"))
    fps = parse_fps(video.get("avg_frame_rate"))
    if fps is None:
        fps = parse_fps(video.get("r_frame_rate"))

    return GeminiVideoMetadata(
        filename=filename,
        codec=video.get("codec_name"),
        profile=video.get("profile"),
        level=video.get("level"),
        bitrate_bps=bitrate,
        fps=fps,
        pix_fmt=video.get("pix_fmt"),
        duration_sec=round(duration, 3) if duration is not None else None,
        width=video.get("width"),
        height=video.get("height"),
    )


def read_claude_metadata(source, *, filename, raw=False):
    probe = probe_metadata(source, "-show_format", "-show_streams")
    container = probe.get("format", {})
    if raw:
        if "filename" in container:
            container["filename"] = filename
        return probe

    streams = probe.get("streams", [])
    video = first_video_stream(streams)
    audio = next((stream for stream in streams if stream.get("codec_type") == "audio"), None)
    return {
        "container": {
            "format": container.get("format_name"),
            "duration_s": optional_float(container.get("duration")),
            "size_bytes": optional_int(container.get("size")),
            "bitrate_bps": optional_int(container.get("bit_rate")),
        },
        "video": {
            "codec": video.get("codec_name"),
            "profile": video.get("profile"),
            "level": video.get("level"),
            "pix_fmt": video.get("pix_fmt"),
            "width": video.get("width"),
            "height": video.get("height"),
            "fps": parse_fps(video.get("avg_frame_rate")),
            "bitrate_bps": optional_int(video.get("bit_rate")),
            "nb_frames": optional_int(video.get("nb_frames")),
            "color_space": video.get("color_space"),
            "rotation": next(
                (item["rotation"] for item in video.get("side_data_list", []) if "rotation" in item),
                None,
            ),
        },
        "audio": None if audio is None else {
            "codec": audio.get("codec_name"),
            "sample_rate_hz": optional_int(audio.get("sample_rate")),
            "channels": audio.get("channels"),
            "bitrate_bps": optional_int(audio.get("bit_rate")),
        },
    }
