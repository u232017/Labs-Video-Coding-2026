# Seminar 1 unit test results

**52 passed, 0 failed** in 1.14 seconds.

| Area | Passed |
| --- | ---: |
| RGB and YUV color conversion | 4 |
| Image resizing with mocked FFmpeg | 18 |
| Zigzag and inverse zigzag | 5 |
| Quantization tables | 6 |
| DCT encoding and decoding | 8 |
| Run-length encoding and decoding | 6 |
| DWT encoding and decoding | 5 |
| **Total** | **52** |

The [test suite](test_first_seminar.py) was run with Python 3.13.12 and pytest 8.3.5. To display each test case and its result, run this command from the repository root.

```powershell
python -B -m pytest -v -p no:cacheprovider seminar1
```
