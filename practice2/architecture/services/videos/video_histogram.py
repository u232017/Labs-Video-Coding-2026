import subprocess

from .video_formats import VIDEO_FORMATS


def render_yuv_histogram(source, output):
    subprocess.run(
        [
            "ffmpeg", "-nostdin", "-v", "error", "-xerror",
            "-protocol_whitelist", "file", "-format_whitelist", VIDEO_FORMATS,
            "-i", str(source), "-map", "0:V:0", "-an",
            "-vf", "format=yuv444p,histogram=display_mode=parade:components=7:levels_mode=logarithmic",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            str(output),
        ],
        check=True, capture_output=True, timeout=300,
    )
