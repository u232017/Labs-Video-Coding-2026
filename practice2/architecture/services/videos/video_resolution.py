from .video_job import run_media
from ..color.effects import VIDEO_EFFECT_FILTERS


def resize_output(converted, width, height, *, bitrate=None, copy_audio=False, display_ratio=None, effect="original"):
    """Build one FFmpeg output, usable alone or alongside other ladder levels."""
    filters = f"scale={width}:{height},setsar=1"
    options = []
    preset = "fast"
    if display_ratio is not None:
        fit_width = min(width, max(2, 2 * round(height * display_ratio / 2)))
        fit_height = min(height, max(2, 2 * round(width / display_ratio / 2)))
        filters = (
            f"scale={fit_width}:{fit_height}:flags=bilinear,setsar=1,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2"
        )
    if effect_filter := VIDEO_EFFECT_FILTERS[effect]:
        filters = f"{effect_filter},{filters}"
    if bitrate is not None:
        preset = "ultrafast"
        options = [
            "-b:v", f"{bitrate}k", "-maxrate", f"{bitrate * 12 // 10}k",
            "-bufsize", f"{bitrate * 2}k",
        ]
    return [
        "-map", "0:v:0", "-map", "0:a:0?", "-vf", filters,
        "-c:v", "libx264", "-preset", preset, "-pix_fmt", "yuv420p",
        *options, "-c:a", "copy" if copy_audio else "aac", str(converted),
    ]


def resize_video(source, converted, width, height, *, copy_audio=False, bitrate=None, effect="original", progress=None):
    run_media(
        [
            "ffmpeg", "-nostdin", "-v", "error",
            "-protocol_whitelist", "file",
            "-format_whitelist", "mov,mp4,m4a,3gp,3g2,mj2,matroska,webm",
            "-i", str(source), "-movflags", "+faststart",
            *resize_output(converted, width, height, copy_audio=copy_audio, bitrate=bitrate, effect=effect),
        ],
        progress=progress,
        timeout=300 if bitrate is None else 1800,
    )
