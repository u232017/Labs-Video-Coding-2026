import json
import subprocess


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
