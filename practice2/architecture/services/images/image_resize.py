import subprocess
from pathlib import Path

from ..color.effects import color_effect_filter

FACTORS = (2, 4, 8)
ALGORITHMS = ("bilinear", "bicubic", "lanczos", "neighbor")


def image_resize(resizing_factor, img, algorithm="", *, output=None, effect="original"):
    if (resizing_factor is not None and resizing_factor not in FACTORS) or algorithm not in ("", *ALGORITHMS):
        print("\nERROR: Invalid resizing factor or algorithm.\n")
        return

    filters = []
    if resizing_factor is not None:
        filters.append(f"scale=iw/{resizing_factor}:ih/{resizing_factor}")
    if effect_filter := color_effect_filter(effect):
        filters.append(effect_filter)

    suffix = f"_{algorithm}" if algorithm else ""
    if output is None:
        size = f"_{resizing_factor}" if resizing_factor is not None else ""
        output = Path("Exercise4_sources/output_4") / f"resized{size}{suffix}.jpg"

    command = ["ffmpeg", "-i", str(img), "-update", "1"]
    if filters:
        command.extend(["-vf", ",".join(filters)])
    if algorithm:
        command.extend(["-sws_flags", algorithm])
    subprocess.run([*command, str(output)], check=True)
