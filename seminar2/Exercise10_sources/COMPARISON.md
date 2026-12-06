# Seminar 2 Exercise 10 comparison

Claude Sonnet 5.5 and Gemini 4 Neon received the same Exercise 4 task. Both were asked to inspect an uploaded video with FFprobe and return at least five metadata fields as JSON. The implementation comparison uses their original answers. The output comparison uses the saved API responses from Exercises 4 and 10. [Claude prompt and answer](PROMPTS_claude.md) · [Gemini prompt and answer](PROMPTS_gemini.md)

## Implementation comparison

| Aspect | Claude Sonnet 5.5 | Gemini 4 Neon | Changes made for this repository |
|---|---|---|---|
| Container communication | Used the Docker SDK to run FFprobe inside a named container. The shared volume made the file available to both containers. This required mounting the Docker socket, which gave the API broad control over Docker, and depended on a fixed container name. | Used an HTTP worker, which was closer to this repository's architecture. It proposed a second worker API and passed a path through a shared volume. The worker checked whether the path existed but did not check whether it stayed inside the shared directory. | Discarded both standalone Compose configurations and Gemini's worker Dockerfile and wrapper. Both routes reuse the existing `FFMPEG_URL` worker and forward the multipart upload itself. Local execution uses the same service when `FFMPEG_URL` is unset. |
| Endpoint and uploads | Proposed `POST /video/probe` with a multipart field named `file`. It generated a unique upload path and cleaned it up in a `finally` block. | Proposed `POST /video/metadata` with a multipart field named `file`. It also generated a unique path and cleaned it up, but its route would collide with Exercise 4's existing route. | Registered `POST /ai-check/video/metadata/claude` and `POST /ai-check/video/metadata/gemini` under **AI Check**. Both use the existing `video` field, upload limit, concurrency limit, and temporary-file handling. The original `/video/metadata` route retains its response format. |
| FFprobe and error handling | Requested the container and all streams in JSON. The code used an argument list and handled Docker errors, but set no explicit deadline for the probe. | Requested the same FFprobe data through `subprocess.run`. Its HTTP request had a timeout, but its FFprobe process could continue after that request timed out. | Extracted a shared `probe_metadata` helper from Exercise 4 with the existing protocol and format restrictions and a 30-second FFprobe timeout. Exercise 4 still selects its original fields. The two comparisons request the full container and stream data, then format it separately. |
| Metadata parsing | Grouped container, video, and audio fields. It handled missing numeric values and exposed useful details such as frame count, color space, and rotation. Its answer described container bitrate as a fallback, but its code returned video and container bitrates separately. | Used a typed, flat response and kept the upload filename. It proposed stream-to-container fallback for bitrate and duration, but strings such as `N/A` bypassed that fallback and could fail numeric conversion. A truthy `0/0` average frame rate also prevented fallback to the nominal frame rate. | Kept Claude's two bitrate fields and made numeric parsing tolerate unavailable values. Gemini now parses each candidate before falling back to container bitrate or duration, or to the nominal frame rate. The summaries skip attached cover art when choosing the first video stream. |
| Response modes | Offered a readable summary and `?raw=true` to inspect the full FFprobe report. | Offered a compact Pydantic response suited to reading the main video properties. It provided no raw or audio view. | Preserved both response designs. Claude's raw report displays the original upload filename in place of the temporary server path. Gemini's example JSON was useful as a reference and did not need to be part of the application. |

[Shared FFprobe helper](../s1_refactor/services/video_metadata.py) · [Claude and Gemini adapters](../s1_refactor/services/video_metadata_ai.py) · [API routes](../s1_refactor/app/main.py)

## Saved output comparison

The Exercise 10 responses identify the upload as `BigBuckBunny_320x180.mp4`. The Exercise 4 response has no filename. Its shared metadata matches the Exercise 10 reports, which is consistent with the same clip.

| Measurement | Original Exercise 4 API | Gemini 4 Neon | Claude Sonnet 5.5 summary | Claude Sonnet 5.5 raw report |
|---|---|---|---|---|
| Video codec, profile, and level | H.264, Constrained Baseline, `13` | Same | Same | Same |
| Dimensions and pixel format | 320 × 180, `yuv420p` | Same | Same | Same |
| Average frame rate | 24 fps | 24 fps | 24 fps | `24/1` |
| Video bitrate | 702,655 bps | 702,655 bps | 702,655 bps | `"702655"` |
| Container bitrate | 867,212 bps | Omitted | 867,212 bps | `"867212"` |
| Duration | 596.458333 s from the video stream | 596.458 s from the video stream, rounded to three decimal places | 596.458333 s from the container | Video and container both report `"596.458333"` s. Audio reports `"596.245333"` s. |
| Video frame count | Omitted | Omitted | 14,315 | `"14315"` |
| Audio | Omitted | Omitted | AAC stereo, 48,000 Hz, 159,997 bps | AAC LC stereo, 48,000 Hz, 159,997 bps, with stream details and tags |
| File size and format | Omitted | Filename only | 64,657,027 bytes and FFprobe's MOV/MP4 format family | Same size and format family, plus filename and container tags |

The common measurements agree. Gemini's duration differs by 0.000333 seconds because it rounds to milliseconds. Claude's summary reports separate stream and container bitrates, just as Exercise 4 does. Gemini returns one bitrate with a container fallback, so the value can describe the whole file when the video stream bitrate is unavailable. In this clip the video bitrate was available, so the fallback was unused. Claude's raw report preserves FFprobe's numeric strings and fractions, while the summaries convert those fields to JSON numbers.

[Exercise 4 response](../Exercise4_sources/response_1796469987903.json) · [Gemini response](response_1796562180605_gemini.json) · [Claude summary](response_1796562247848_claude_false.json) · [Claude raw response](response_1796562287607_claude_true.json)

# Verdict

Since neither of the LLMs (Gemini or Claude) had access to the structure of our repository or access to it in any way, the context provided may have been lacking if our objective was to produce accurate implementations of the endpoint chosen for this prompt battle. That exercise was number 4, returning at least 5 relevant points of metadata from a given video file, the initial implementation of which was incompatible with our application's structure, though that was easily resolved through a prompt (present in the Exercise10_sources folder).

As we've said, both implementations were erroneous bbecause they lacked understanding of our already existed application, so they assumed things that weren't present in it or decided to buid the application themselves, in the case of claude.
Aside from that, the results obtained are rather intersting, Gemini's file contains the same data as the one generated by our API's original implementation, while Claude goes off on its own and makes a file with many more data points, exceedig the "at least five" datapoints rule from the slides.