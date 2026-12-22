import json
import subprocess

from .video_formats import VIDEO_FORMATS
from .video_job import run_media


def encode_video_gop(source, output, g, bf, *, progress=None):
    run_media(
        [
            "ffmpeg", "-nostdin", "-v", "error", "-xerror",
            "-protocol_whitelist", "file", "-format_whitelist", VIDEO_FORMATS,
            "-i", str(source), "-map", "0:V:0", "-an",
            "-c:v", "libx264", "-preset", "medium", "-crf", "23",
            "-pix_fmt", "yuv420p", "-sc_threshold", "0",
            "-g", str(g), "-bf", str(bf), str(output),
        ],
        progress=progress, timeout=300,
    )


def read_video_gop(source):
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-protocol_whitelist", "file",
            "-format_whitelist", VIDEO_FORMATS, "-select_streams", "V:0",
            "-show_frames", "-show_entries", "frame=pict_type,pkt_size",
            "-of", "json", str(source),
        ],
        check=True, capture_output=True, timeout=60,
    )
    frames = json.loads(result.stdout).get("frames", [])
    if not frames:
        raise ValueError("No video frames found")

    return {
        "sequence": "".join(frame.get("pict_type", "?") for frame in frames),
        "frames": [
            {
                "type": frame.get("pict_type", "?"),
                "size_bytes": int(frame["pkt_size"]) if frame.get("pkt_size", "N/A") != "N/A" else None,
            }
            for frame in frames
        ],
    }
