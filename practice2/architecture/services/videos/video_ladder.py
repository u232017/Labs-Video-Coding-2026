import subprocess
from zipfile import ZipFile

from .video_metadata import probe_metadata
from .video_resolution import resize_video


# Width, height and target video bitrate in decimal kb/s.
LADDER = ((1920, 1080, 5000), (1280, 720, 2800), (854, 480, 1400), (640, 360, 700))


def _display_ratio(source):
    metadata = probe_metadata(
        source, "-select_streams", "v:0", "-show_entries",
        "stream=width,height,display_aspect_ratio:stream_side_data=rotation",
    )
    if not metadata["streams"]:
        raise ValueError("Missing video stream")
    stream = metadata["streams"][0]
    ratio = stream["width"] / stream["height"]
    dar = stream.get("display_aspect_ratio", "")
    if ":" in dar:
        x, y = map(int, dar.split(":"))
        if x > 0 and y > 0:
            ratio = x / y
    if any(item.get("rotation", 0) % 180 for item in stream.get("side_data_list", [])):
        return 1 / ratio
    return ratio


def _encode_level(resized, output, width, height, rate):
    subprocess.run(
        [
            "ffmpeg", "-nostdin", "-v", "error",
            "-i", str(resized), "-map", "0:V:0", "-map", "0:a:0?",
            "-vf", f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2",
            "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p",
            "-b:v", f"{rate}k", "-maxrate", f"{rate * 12 // 10}k", "-bufsize", f"{rate * 2}k",
            "-force_key_frames", "expr:gte(t,n_forced*2)", "-sc_threshold", "0",
            "-c:a", "aac", "-b:a", "128k", "-ac", "2", "-movflags", "+faststart", str(output),
        ],
        check=True, capture_output=True, timeout=300,
    )


def build_ladder(source, directory, *, levels=LADDER):
    ratio = _display_ratio(source)
    resized = directory / "resized.mkv"
    archive = directory / "encoding-ladder.zip"
    manifest = ["file,width,height,target_video_kbps"]
    with ZipFile(archive, "w") as bundle:
        for width, height, rate in levels:
            output = directory / f"{height}p.mp4"
            # Fit the picture inside this level before padding to the final size.
            fit_width = min(width, max(2, 2 * round(height * ratio / 2)))
            fit_height = min(height, max(2, 2 * round(width / ratio / 2)))
            resize_video(source, resized, fit_width, fit_height, copy_audio=True)
            _encode_level(resized, output, width, height, rate)
            resized.unlink()
            bundle.write(output, output.name)
            output.unlink()
            manifest.append(f"{output.name},{width},{height},{rate}")
        bundle.writestr("ladder.csv", "\n".join(manifest) + "\n")
    return archive
