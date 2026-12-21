import subprocess


def resize_video(source, converted, width, height, *, copy_audio=False):
    subprocess.run(
        [
            "ffmpeg", "-nostdin", "-v", "error",
            "-protocol_whitelist", "file",
            "-format_whitelist", "mov,mp4,m4a,3gp,3g2,mj2,matroska,webm",
            "-i", str(source),
            "-map", "0:v:0", "-map", "0:a:0?",
            "-vf", f"scale={width}:{height},setsar=1",
            "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p",
            "-c:a", "copy" if copy_audio else "aac",
            "-movflags", "+faststart", str(converted),
        ],
        check=True,
        capture_output=True,
        timeout=300,
    )
