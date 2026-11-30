import subprocess
from pathlib import Path

FACTORS = (2, 4, 8)
ALGORITHMS = ("bilinear", "bicubic", "lanczos", "neighbor")


def image_resize(resizing_factor, img, algorithm="", *, output=None):
    if resizing_factor not in FACTORS or algorithm not in ("", *ALGORITHMS):
        print("\nERROR: Invalid resizing factor.\n")
        return

    scale = f"scale=iw/{resizing_factor}:ih/{resizing_factor}"
    suffix = f"_{algorithm}" if algorithm else ""
    if output is None:
        output = Path("Exercise4_sources/output_4") / f"resized_{resizing_factor}{suffix}.jpg"

    command = ["ffmpeg", "-i", str(img), "-update", "1", "-vf", scale]
    if algorithm:
        command.extend(["-sws_flags", algorithm])
    subprocess.run([*command, str(output)], check=True)
