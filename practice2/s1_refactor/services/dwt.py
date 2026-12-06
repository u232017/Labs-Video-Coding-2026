import numpy as np
import pywt


class DWTEncoder:

    def encode(self, matrix, wavelet="haar", quantization=1.0):
        LL, (cH, cV, HH) = pywt.dwt2(np.array(matrix), wavelet)
        return {"subbands": {"LL": np.round(LL / quantization), "LH": np.round(cV / quantization), "HL": np.round(cH / quantization), "HH": np.round(HH / quantization)}, "wavelet": wavelet, "quantization": quantization, "shape": np.array(matrix).shape}

    def decode(self, encoded):
        s, q = encoded["subbands"], encoded["quantization"]
        reconstructed = pywt.idwt2((s["LL"]*q, (s["HL"]*q, s["LH"]*q, s["HH"]*q)), encoded["wavelet"])
        return np.clip(np.round(reconstructed[:encoded["shape"][0], :encoded["shape"][1]]), 0, 255).astype(int).tolist()
