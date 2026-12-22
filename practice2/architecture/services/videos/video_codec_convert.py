import json
import subprocess
from fractions import Fraction
from tempfile import TemporaryFile
from time import monotonic
from typing import Literal

from .video_formats import VIDEO_FORMATS
from .video_job import run_media
from .video_metadata import probe_metadata
from ..color.effects import ColorEffect, VIDEO_EFFECT_FILTERS


VideoCodec = Literal["VP8", "VP9", "H.265", "AV1", "AV1 Speedrun"]
ENCODERS = {
    "VP8": ["libvpx", "-deadline", "good", "-cpu-used", "5", "-b:v", "2M"],
    "VP9": ["libvpx-vp9", "-cpu-used", "5", "-crf", "32", "-b:v", "0"],
    "H.265": ["libx265", "-preset", "fast", "-crf", "26", "-tag:v", "hvc1"],
    "AV1 Speedrun": ["libsvtav1", "-preset", "11", "-crf", "38", "-svtav1-params", "fast-decode=1"],
    "AV1": ["libaom-av1", "-cpu-used", "8", "-crf", "32", "-b:v", "0"],
}
SOURCE_ENCODERS = {
    "h264": ["libx264", "-preset", "fast", "-crf", "23"],
    "hevc": ["libx265", "-preset", "fast", "-crf", "26"],
    "vp8": ENCODERS["VP8"],
    "vp9": ENCODERS["VP9"],
    "av1": ENCODERS["AV1"],
    "mpeg4": ["mpeg4", "-q:v", "5"],
    "mpeg2video": ["mpeg2video", "-q:v", "3"],
    "mjpeg": ["mjpeg", "-q:v", "3"],
    "prores": ["prores_ks", "-profile:v", "3"],
}


def _video_bitrate(path, stream, duration):
    if stream.get("bit_rate"):
        return int(stream["bit_rate"])
    # WebM usually omits bit_rate. Count only video payload, excluding audio and container overhead.
    with TemporaryFile() as packets:
        subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "packet=size", "-of", "default=nw=1:nk=1", str(path)],
            stdout=packets, stderr=subprocess.PIPE, check=True, timeout=60,
        )
        packets.seek(0)
        total = sum(int(line) for line in packets if line.strip().isdigit())
    return round(total * 8 / duration)


def _write_properties(encoded, output, codec, progress):
    info = probe_metadata(encoded, "-show_streams", "-show_format")
    video = info["streams"][0]
    audio = next((s["codec_name"] for s in info["streams"] if s["codec_type"] == "audio"), "none")
    duration = float(video.get("duration") or info["format"]["duration"])
    rate = video["avg_frame_rate"]
    fps = float(Fraction(rate if rate != "0/0" else video["r_frame_rate"]))
    bitrate = _video_bitrate(encoded, video, duration)
    summary = (
        f"{codec} | {video['width']}x{video['height']} | {fps:g} fps | "
        f"Video: {bitrate} bps | Duration: {duration:.3f} s | Audio: {audio.upper()}"
    )
    options = ["-movflags", "+faststart"]
    if codec == "H.265":
        options.extend(["-tag:v", "hvc1"])
    elif output.suffix == ".webm":
        options = ["-metadata:s:v:0", f"BPS={bitrate}"]
    run_media(
        ["ffmpeg", "-nostdin", "-v", "error", "-i", str(encoded), "-map", "0",
         "-c", "copy", "-metadata", f"comment={summary}", *options, str(output)],
        progress=progress, timeout=60,
    )
    return {"fps": fps, "bitrate": bitrate, "width": video["width"], "height": video["height"]}


def measure_quality(source, output, progress):
    # Compare corresponding frames after normalizing the reference dimensions.
    width, height = progress.metrics["width"], progress.metrics["height"]
    fps = progress.metrics["fps"] or 30
    timeline = f"settb=AVTB,setpts=N/({fps}*TB)"
    progress.stage = "quality"
    command = ["ffmpeg", "-nostdin", "-v", "error"]
    for path in (output, source):
        command.extend(["-protocol_whitelist", "file", "-format_whitelist", VIDEO_FORMATS, "-i", str(path.resolve())])
    command.extend([
        "-lavfi", f"[0:v]{timeline}[dist];[1:v]scale={width}:{height},"
                  f"{timeline}[ref];[dist][ref]libvmaf=log_fmt=json:log_path=score.json:n_threads=4",
        "-an", "-f", "null", "-",
    ])
    try:
        run_media(command, cwd=output.parent, progress=progress, timeout=300)
        report = json.loads((output.parent / "score.json").read_bytes())
        return round(report["pooled_metrics"]["vmaf"]["mean"], 2)
    except (subprocess.SubprocessError, OSError, ValueError, KeyError):
        return None  # The conversion is still useful on FFmpeg builds without libvmaf.


def convert_video(source, directory, codec: VideoCodec, *, effect: ColorEffect = "original", progress=None, quality=False):
    extension, audio = ("mp4", "aac") if codec in ("H.265", "AV1 Speedrun") else ("webm", "libopus")
    speedrun = codec == "AV1 Speedrun"
    slug = codec.lower().replace(".", "").replace(" ", "_")
    output = directory / f"converted_{slug}.{extension}"
    encoded = output.with_name(f"encoded_{output.name}")
    start = monotonic()
    filters = ["pad=ceil(iw/2)*2:ceil(ih/2)*2"]
    if effect_filter := VIDEO_EFFECT_FILTERS[effect]:
        filters.insert(0, effect_filter)
    run_media(
        [
            "ffmpeg", "-nostdin", "-v", "error", "-xerror",
            *(["-progress", str(progress)] if progress is not None else []),
            "-protocol_whitelist", "file", "-format_whitelist", VIDEO_FORMATS,
            "-i", str(source), "-map", "0:V:0", "-map", "0:a:0?",
            "-vf", ",".join(filters), "-pix_fmt", "yuv420p",
            "-c:v", *ENCODERS[codec],
            *([] if speedrun else ["-threads:v", "4"]),
            "-c:a", audio, "-ac", "2", "-b:a", "128k",
            str(encoded),
        ],
        progress=progress, timeout=300,
    )
    try:
        seconds = monotonic() - start
        metrics = _write_properties(encoded, output, codec, progress)
        if progress is not None:
            progress.metrics.update(metrics, seconds=round(seconds, 3))
            if quality:
                progress.metrics["vmaf"] = measure_quality(source, output, progress)
    finally:
        encoded.unlink(missing_ok=True)
    return output


def apply_video_effect(source, directory, effect: ColorEffect, *, output_suffix=".mp4", progress=None, quality=False):
    source_info = probe_metadata(source, "-select_streams", "V:0", "-show_entries", "stream=codec_name")
    if not source_info.get("streams"):
        raise ValueError("No video stream found")
    source_codec = source_info["streams"][0]["codec_name"]
    encoder = SOURCE_ENCODERS.get(source_codec, ["libx264", "-preset", "fast", "-crf", "23"])
    suffix = output_suffix.lower()
    if suffix not in {".avi", ".mkv", ".mov", ".mp4", ".webm"}:
        suffix = ".mp4"
    output = directory / f"color_effect{suffix}"
    effect_filter = VIDEO_EFFECT_FILTERS[effect]
    filters = ["pad=ceil(iw/2)*2:ceil(ih/2)*2"]
    if effect_filter:
        filters.insert(0, effect_filter)
    start = monotonic()
    run_media(
        [
            "ffmpeg", "-nostdin", "-v", "error", "-xerror",
            *(["-progress", str(progress)] if progress is not None else []),
            "-protocol_whitelist", "file", "-format_whitelist", VIDEO_FORMATS,
            "-i", str(source), "-map", "0:V:0", "-map", "0:a:0?",
            "-vf", ",".join(filters), "-pix_fmt", "yuv420p",
            "-c:v", *encoder, "-threads:v", "4", "-c:a", "copy", str(output),
        ],
        progress=progress, timeout=300,
    )
    if progress is not None:
        info = probe_metadata(output, "-show_streams", "-show_format")
        video = next(stream for stream in info["streams"] if stream["codec_type"] == "video")
        duration = float(video.get("duration") or info["format"]["duration"])
        frame_rate = video["avg_frame_rate"]
        fps = float(Fraction(frame_rate if frame_rate != "0/0" else video["r_frame_rate"]))
        progress.metrics.update(
            width=video["width"], height=video["height"], fps=fps,
            bitrate=_video_bitrate(output, video, duration), seconds=round(monotonic() - start, 3),
        )
        if quality:
            progress.metrics["vmaf"] = measure_quality(source, output, progress)
    return output
