from fractions import Fraction
import json
import subprocess

from .video_formats import VIDEO_FORMATS


def probe_metadata(source, *output_options):
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-protocol_whitelist", "file",
            "-format_whitelist", VIDEO_FORMATS, *output_options, "-of", "json", str(source),
        ],
        check=True, capture_output=True, timeout=30,
    )
    return json.loads(result.stdout)


def read_video_metadata(source):
    metadata = probe_metadata(
        source, "-select_streams", "V:0", "-show_entries",
        "stream=codec_name,profile,level,width,height,bit_rate,avg_frame_rate,pix_fmt,duration"
        ":format=bit_rate,duration",
    )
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
