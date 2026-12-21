import numpy as np

from ..color.colorTranslator import ColorTranslator
from .dct import DCTEncoder
from .run_length import Runlenght_decode, Runlenght_encode


def encode_jpeg(image, quality):
    rgb = np.asarray(image.convert("RGB"), dtype=np.float64)
    y, _, _ = ColorTranslator.rgb_to_yuv(rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2])
    height, width = y.shape
    padded = np.pad(y, ((0, -height % 8), (0, -width % 8)), mode="edge")
    reconstructed = np.empty_like(padded)
    encoder = DCTEncoder()
    total_rle = 0

    for row in range(0, padded.shape[0], 8):
        for col in range(0, padded.shape[1], 8):
            block = np.s_[row:row + 8, col:col + 8]
            runs = Runlenght_encode(encoder.encode(padded[block], quality))
            total_rle += len(runs)
            reconstructed[block] = encoder.decode(Runlenght_decode(runs), quality)

    mse = np.mean((y - reconstructed[:height, :width]) ** 2)
    psnr = 10 * np.log(255 ** 2 / mse) / np.log(10) if mse > 0 else None

    # Estimate the size using the original 9-byte header and 3 bytes per RLE pair.
    return {"size_bytes": 9 + 3 * total_rle, "psnr_db": psnr}
