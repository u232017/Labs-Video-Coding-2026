import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory


def encode_for_target(source, output, codec, target_size_bytes):
    low, high = (1, 31) if codec == "mjpeg" else (0, 1024)
    smallest = best = None

    while low <= high:
        compression = (low + high) // 2
        if codec == "mjpeg":
            quality = ["-q:v", str(compression)]
        else:
            quality = ["-q:v", "15"]
            if compression:
                quality += ["-layer_rates", str(compression)]

        subprocess.run(
            ["ffmpeg", "-y", "-i", str(source), "-frames:v", "1",
             "-c:v", codec, *quality, "-f", "image2", "-update", "1", str(output)],
            check=True, capture_output=True,
        )
        encoded = output.read_bytes()
        if smallest is None or len(encoded) < len(smallest):
            smallest = encoded

        if len(encoded) <= target_size_bytes:
            if best is None or len(encoded) >= len(best):
                best = encoded
            high = compression - 1
        else:
            low = compression + 1

    output.write_bytes(best if best is not None else smallest)
    return output.stat().st_size


def measure_quality(source, output, metric, field):
    result = subprocess.run(
        ["ffmpeg", "-i", str(source), "-i", str(output), "-filter_complex_threads", "1",
         "-lavfi", f"[0:v]format=yuv444p[a];[1:v]format=yuv444p[b];[a][b]{metric}",
         "-frames:v", "1", "-f", "null", "-"],
        check=True, capture_output=True, text=True,
    )
    match = re.search(rf"\b{field}:([\d.]+|inf)", result.stderr)
    if match is None:
        raise ValueError(f"FFmpeg did not report {metric}")
    value = match.group(1)
    return None if value == "inf" else float(value)


def compare_codecs(image, target_size_bytes):
    results = {"target_size_bytes": target_size_bytes}
    with TemporaryDirectory() as directory:
        source = Path(directory) / "input.png"
        image.save(source)
        for name, codec, filename in (
            ("jpeg", "mjpeg", "compressed.jpg"),
            ("jpeg2000", "jpeg2000", "compressed.jp2"),
        ):
            output = Path(directory) / filename
            size = encode_for_target(source, output, codec, target_size_bytes)
            results[name] = {
                "size_bytes": size,
                "target_met": size <= target_size_bytes,
                "psnr_db": measure_quality(source, output, "psnr", "average"),
                "ssim": measure_quality(source, output, "ssim", "All"),
            }
    return results
