import subprocess

from .video_ladder import archive_ladder, encode_ladder
from .video_metadata import probe_metadata


def build_stream_ladder(source, directory, *, progress=None):
    outputs = encode_ladder(source, directory, progress=progress)
    probe = probe_metadata(outputs[0], "-show_entries", "stream=codec_type")
    has_audio = any(stream["codec_type"] == "audio" for stream in probe["streams"])

    # Package the aligned renditions with stream copy, as in Exercise 5's package.ps1.
    command = ["ffmpeg", "-nostdin", "-v", "error"]
    variants = []
    for output in outputs:
        command.extend(["-i", output.name])
    for index, output in enumerate(outputs):
        command.extend(["-map", f"{index}:v:0"])
        if has_audio:
            command.extend(["-map", f"{index}:a:0"])
        variant = f"v:{index}"
        if has_audio:
            variant += f",a:{index}"
        variants.append(f"{variant},name:{output.stem}")

    command.extend([
        "-c", "copy", "-f", "hls", "-hls_time", "2", "-hls_playlist_type", "vod",
        "-hls_flags", "independent_segments", "-master_pl_name", "master.m3u8",
        "-var_stream_map", " ".join(variants),
        "-hls_segment_filename", "%v/seg%03d.ts", "%v/index.m3u8",
    ])
    subprocess.run(command, cwd=directory, check=True, capture_output=True, timeout=300)
    archive_ladder(outputs, directory)
