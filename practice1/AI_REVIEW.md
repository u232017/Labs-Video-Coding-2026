# Docker image and Compose review

Reviewed `s1_refactor/Dockerfile.api`, `s1_refactor/Dockerfile.ffmpeg`, and `s1_refactor/compose.yaml`.

Both images include the Python base, runtime packages such as NumPy, SciPy, Pillow and PyWavelets, and a static FFmpeg binary. The API image also includes pytest, coverage tooling, and test files. Neither Dockerfile sets `USER`, and Compose does not override the user, so both services run as root. The dependency manifests are copied and installed before application code, which allows source edits to reuse cached dependency layers.

## Suggestions and decisions

| Suggestion | Decision | Why |
| --- | --- | --- |
| Run both services as a non-root user. | Accepted for implementation | Port 8000 does not require root. Check that the services can still create temporary files and that pytest can write coverage data. |
| Pin the external FFmpeg image to a verified digest. | Accepted for implementation | Both Dockerfiles currently use a mutable `latest` tag. A digest makes the source binary reproducible across builds. |
| Keep dependency installation before copying source code. | Accepted, already in place | Changes to application code can reuse dependency layers. The API also installs test dependencies separately, so a change to the test manifest can reuse the runtime dependency layer. |
| Remove FFmpeg and test dependencies from the existing API image. | Rejected | `docker compose run api pytest` uses that image to exercise FFmpeg-backed endpoints. Removing these dependencies would break the required test workflow. |
| Copy the entire repository into both images. | Rejected | Targeted copies keep unrelated files out of the images and prevent unrelated changes from invalidating the source layers. |
| Move `FFMPEG_URL` into a Docker secret. | Rejected | Its value is an internal service address. No credentials were found in the reviewed files. |

## Image sizes

The following locally tagged images were observed with `docker images` before any changes for this review. Their build provenance was not verified against the current Dockerfiles.

| Image | ID | Before disk usage | Before content size | After |
| --- | --- | ---: | ---: | --- |
| `s1_refactor-api:latest` | `1693540e4038` | 762 MB | 191 MB | Pending |
| `s1_refactor-ffmpeg:latest` | `af6a4075001b` | 753 MB | 189 MB | Pending |

The accepted changes have not been applied. For a reproducible comparison, build the current Dockerfiles under a dedicated baseline tag before editing and rebuild the modified Dockerfiles under a different tag. Verify the API, worker health check, and `docker compose run api pytest` before recording the after sizes.
