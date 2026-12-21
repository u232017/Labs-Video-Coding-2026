from zipfile import ZipFile

from .video_formats import VIDEO_FORMATS
from .video_job import run_media
from .video_metadata import probe_metadata
from .video_resolution import resize_output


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


def encode_ladder(source, directory, *, progress=None):
    ratio = _display_ratio(source)
    command = [
        "ffmpeg", "-nostdin", "-v", "error", "-protocol_whitelist", "file",
        *(["-progress", str(progress)] if progress is not None else []),
        "-format_whitelist", VIDEO_FORMATS, "-i", str(source),
    ]
    outputs = []
    # Decode once. Each output gets its own filter and single-pass encoder.
    for width, height, rate in LADDER:
        output = directory / f"{height}p.mp4"
        outputs.append(output)
        command.extend([
            "-force_key_frames", "expr:gte(t,n_forced*2)", "-sc_threshold", "0",
            "-b:a", "128k", "-ac", "2",
            *resize_output(output, width, height, bitrate=rate, display_ratio=ratio),
        ])

    run_media(command, progress=progress, timeout=1800)
    return outputs


def archive_ladder(outputs, directory):
    archive = directory / "encoding-ladder.zip"
    with ZipFile(archive, "w") as bundle:
        for output in outputs:
            bundle.write(output, output.name)
            output.unlink()
    return archive


def build_ladder(source, directory, *, progress=None):
    return archive_ladder(encode_ladder(source, directory, progress=progress), directory)
