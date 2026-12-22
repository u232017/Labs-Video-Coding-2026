from .video_job import run_media

from .video_formats import VIDEO_FORMATS


def change_video_chroma_sampling(source, output, sampling, *, progress=None):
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
    run_media(command, progress=progress, timeout=300)
