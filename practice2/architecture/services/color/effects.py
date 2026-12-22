from typing import Literal

from PIL import ImageOps


ColorEffect = Literal["original", "sepia", "black-and-white", "negative"]

VIDEO_EFFECT_FILTERS = {
    "original": None,
    "sepia": (
        "colorchannelmixer=rr=.393:rg=.769:rb=.189:"
        "gr=.349:gg=.686:gb=.168:br=.272:bg=.534:bb=.131"
    ),
    "black-and-white": "hue=s=0",
    "negative": "negate",
}


def apply_image_effect(image, effect: ColorEffect):
    pixels = image.convert("RGB")
    if effect == "sepia":
        return ImageOps.colorize(ImageOps.grayscale(pixels), "#000000", "#f4e3c1")
    if effect == "black-and-white":
        return ImageOps.grayscale(pixels).convert("RGB")
    if effect == "negative":
        return ImageOps.invert(pixels)
    return pixels
