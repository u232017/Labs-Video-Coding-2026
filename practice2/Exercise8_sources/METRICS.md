# Practice 2 · Exercise 8 · AI refactoring

## Before and after

The baseline is commit `70fb13efc5cfa623e1fbbfdec5b1b86323894e50`. The measurements cover the Practice 2 application and its services, including the first-party frontend. Test files, bundled third-party JavaScript, media files, generated outputs and earlier practices are excluded from the source line count. Coverage and Radon measure Python code.

| Metric | Before | After | Change |
| --- | ---: | ---: | ---: |
| Total lines of code (cloc) | 3,682 | 3,580 | −102 (−2.77%) |
| Python lines of code | 1,725 | 1,637 | −88 (−5.10%) |
| JavaScript lines of code | 1,322 | 1,308 | −14 (−1.06%) |
| Python test coverage | 85.75% | 89.16% | +3.41 percentage points |
| Executable Python statements | 1,186 | 1,098 | −88 |
| Statements missed by tests | 169 | 119 | −50 |
| Average cyclomatic complexity (Radon) | 3.93 (A) | 3.37 (A) | −14.29% |
| Sum of cyclomatic complexity scores | 389 | 357 | −32 (−8.23%) |
| Highest complexity score | 18 | 16 | −2 |
| Blocks rated C–F (complexity above 10) | 5 | 4 | −1 |
| Tests passed | 76/76 | 76/76 | 0 |

Radon analyzed 99 blocks before and 106 after. The sum of the complexity scores also decreases, accounting for the addition of shared functions. The coverage increase comes from removing duplicated code and exercising shared paths with the existing tests. The test suite is identical in both measurements.

## Code improvements

| Before | After |
| --- | --- |
| Video endpoints repeatedly checked upload size and copied the upload to a temporary file. | One size check and upload-staging function are reused across the video endpoints. |
| Download endpoints each managed a temporary directory, tracked whether a response was created and implemented their own cleanup. | Shared directory and response helpers clean up failed conversions immediately and keep successful files available until the response finishes. |
| Local processing endpoints repeated exception-to-HTTP-status conversions. | A common context manager translates subprocess errors, timeouts and filesystem failures, while each endpoint supplies its original error messages. |
| Image resizing and chroma conversion repeated the same temporary PNG/JPEG processing steps. | Both use the same local image pipeline with their existing FFmpeg service functions. |
| The two frontend workspaces duplicated file picker, drag-and-drop and elapsed-time logic. | Both reuse the same functions in `common.js`. |

The FFmpeg and FFprobe media services, video encoders, image algorithms, and the original API requests and responses are preserved. The resolution endpoint still uses a server-generated filename and verifies the resolved output path is contained within the configured directory.

Some of the largest individual complexity reductions are in HTTP handlers.

| Python function | Before | After |
| --- | ---: | ---: |
| `video_download` | 10 | 4 |
| `video_gop` | 10 | 5 |
| `video_audio_tracks` | 7 | 1 |
| `video_motion_vectors` | 7 | 1 |
| `video_yuv_histogram` | 7 | 1 |
| `encoding_ladder_stream` | 6 | 1 |

## Git diff --stat

Output of `git diff --stat -- practice2/architecture` after the refactor, before adding exercise documentation.

```text
 practice2/architecture/app/frontend/app.js    |  18 +-
 practice2/architecture/app/frontend/common.js |  29 ++
 practice2/architecture/app/frontend/tools.js  |  24 +-
 practice2/architecture/app/frontend/video.js  |   7 +-
 practice2/architecture/app/main.py            | 390 ++++++++++----------------
 5 files changed, 187 insertions(+), 281 deletions(-)
```

Git counts all changed text lines, including blank lines and comments. `cloc` counts source code lines separately.

## Measurement procedure

Run the same commands from the repository root at the baseline revision and with the refactored application. The tools used were cloc 2.06, Radon 6.0.1, Python 3.13.1, pytest 8.3.5, pytest-cov 6.1.1 and coverage 7.18.0. The installed FFmpeg executable was used for media tests.

```powershell
cloc --json --timeout 0 --exclude-dir=vendor,__pycache__,.pytest_cache practice2/architecture/app practice2/architecture/services
python -B -m radon cc -s -a practice2/architecture/app practice2/architecture/services
python -B -m radon cc -s -j practice2/architecture/app practice2/architecture/services
python -B -m pytest -q -c practice2/architecture/pytest.ini practice2/architecture/tests
git diff --stat -- practice2/architecture
```

For cloc, the official 2.06 Perl script was executed with Perl from Git for Windows. The measurement tools and Python test dependencies were kept in temporary directories, using the existing pytest configuration and its 70% coverage requirement. The test runs used separate temporary directories and coverage data files.

## Verification

- The complete existing test suite passed before and after the changes, including actual FFmpeg conversions, the encoding ladder, HLS assets, motion estimation, progress reporting and cancellation.
- The full generated OpenAPI schema matched the baseline exactly, including all 19 documented paths.
- Additional local checks verified that temporary files are cleaned up after successful downloads, subprocess errors, timeouts, invalid input and filesystem errors. They also checked the upload limit for all 11 video POST routes and the worker-proxy response and timeout handling using mocked worker responses.
- All six first-party JavaScript files passed `node --check`. The shared file picker, drag-and-drop, busy-state handling and elapsed timer also passed focused checks with a simulated DOM.
- `git diff --check` passed.

The tests ran locally on Windows. The Docker images and interactive browser playback were not tested in this refactoring session. Both pytest runs reported the same Starlette deprecation warning.
