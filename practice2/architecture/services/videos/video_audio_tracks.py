from fractions import Fraction
import json
import subprocess

from .video_formats import VIDEO_FORMATS
from .video_job import run_media


def package_audio_tracks(source, output, report, *, progress=None):
    run_media(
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
        progress=progress, timeout=300,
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
