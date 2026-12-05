from fractions import Fraction
import json
import subprocess


VIDEO_FORMATS = "mov,matroska,avi,mpeg,mpegts,flv,ogg,asf"


def read_mp4_tracks(source):
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-protocol_whitelist", "file",
            "-format_whitelist", "mov", "-show_entries",
            "stream=index,codec_type,codec_name", "-of", "json", str(source),
        ],
        check=True, capture_output=True, timeout=30,
    )
    tracks = [
        {"index": stream["index"], "type": stream.get("codec_type"), "codec": stream.get("codec_name")}
        for stream in json.loads(result.stdout).get("streams", [])
    ]
    return {"track_count": len(tracks), "tracks": tracks}


def read_video_metadata(source):
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-protocol_whitelist", "file",
            "-format_whitelist", VIDEO_FORMATS, "-select_streams", "V:0",
            "-show_entries",
            "stream=codec_name,profile,level,width,height,bit_rate,avg_frame_rate,pix_fmt,duration"
            ":format=bit_rate,duration",
            "-of", "json", str(source),
        ],
        check=True, capture_output=True, timeout=30,
    )
    metadata = json.loads(result.stdout)
    if not metadata.get("streams"):
        raise ValueError("No video stream found")

    stream = metadata["streams"][0]
    container = metadata.get("format", {})
    frame_rate = stream.get("avg_frame_rate")
    duration = stream.get("duration", container.get("duration"))
    return {
        "codec": stream.get("codec_name"),
        "profile": stream.get("profile"),
        "level": stream.get("level"),
        "width": stream.get("width"),
        "height": stream.get("height"),
        "bitrate_bps": int(stream["bit_rate"]) if "bit_rate" in stream else None,
        "container_bitrate_bps": int(container["bit_rate"]) if "bit_rate" in container else None,
        "fps": float(Fraction(frame_rate)) if frame_rate not in (None, "0/0") else None,
        "pix_fmt": stream.get("pix_fmt"),
        "duration_seconds": float(duration) if duration is not None else None,
    }


def change_video_chroma_sampling(source, output, sampling):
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
    subprocess.run(command, check=True, capture_output=True, timeout=300)


def package_audio_tracks(source, output, report):
    subprocess.run(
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
        check=True, capture_output=True, timeout=300,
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
