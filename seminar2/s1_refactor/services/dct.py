import numpy as np
from scipy.fft import dctn, idctn

from .zigzag import inverse_zigzag, zigzag


Q_50_Luminance = np.array([
    [16, 11, 10, 16, 24, 40, 51, 61],
    [12, 12, 14, 19, 26, 58, 60, 55],
    [14, 13, 16, 24, 40, 57, 69, 56],
    [14, 17, 22, 29, 51, 87, 80, 62],
    [18, 22, 37, 56, 68, 109, 103, 77],
    [24, 35, 55, 64, 81, 104, 113, 92],
    [49, 64, 78, 87, 103, 121, 120, 101],
    [72, 92, 95, 98, 112, 100, 103, 99]
])


def get_quantization_table(quality):
    if quality < 50:
        scale = 5000 / quality
    elif quality == 50:
        return np.array(Q_50_Luminance)
    else:
        scale = 200 - 2 * quality

    table = np.floor((Q_50_Luminance * scale + 50) / 100)
    return np.clip(table, 1, 255)


class DCTEncoder:

    def encode(self, matrix, quality=50):
        Q = get_quantization_table(quality)
        matrix = np.asarray(matrix, dtype=np.float64) - 128
        dct_matrix = dctn(matrix, norm='ortho')
        quantized = np.round(dct_matrix / Q)
        return zigzag(quantized.tolist())

    def decode(self, matrix, quality=50):
        Q = get_quantization_table(quality)
        quantized = np.array(inverse_zigzag(matrix))
        dct_matrix = quantized * Q
        res = idctn(dct_matrix, norm='ortho') + 128
        return np.clip(np.round(res), 0, 255).astype(int).tolist()
