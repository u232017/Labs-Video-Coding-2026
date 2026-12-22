# Independent AI review of [PR #59](https://github.com/u232017/Labs-Video-Coding-2026/pull/59)

OpenAI Codex reviewed [commit 8c993dd](https://github.com/u232017/Labs-Video-Coding-2026/commit/8c993dda8a264590f5e85e7fafaa919600e3b1cd) against [issue #58](https://github.com/u232017/Labs-Video-Coding-2026/issues/58). **Recommendation — request changes.**

### High priority — users cannot choose the requested codec and container

The [workbench](https://github.com/u232017/Labs-Video-Coding-2026/blob/8c993dd/practice2/architecture/app/frontend/app.js#L238-L245) sends effects to `POST /video/resolution`. Its public parameters are `resolution`, `effect` and `bitrate`. The [encoder](https://github.com/u232017/Labs-Video-Coding-2026/blob/8c993dd/practice2/architecture/services/videos/video_resolution.py#L29-L32) always uses libx264. Adding `codec=VP9&format=webm` to a negative-effect request returned HTTP 200 with H.264/MP4. The extra parameters were ignored.

Please expose an effects operation that reuses the existing codec and container settings. Add a test that decodes the result and verifies VP9/WebM as well as H.264/MP4.

### High priority — applying an effect forces a resize

The [resolution selector](https://github.com/u232017/Labs-Video-Coding-2026/blob/8c993dd/practice2/architecture/app/frontend/practice2.html#L83-L95) has no source-size option. Omitting resolution in the API changed a 320×180 clip to 640×360. Users must know the source dimensions and find a matching preset to avoid resizing.

Please add a keep-source-size option for effects and test it alongside explicit resizing. Preserve the existing resize endpoint's default for its current clients.

### What passed

All 82 automated tests passed. All three frames of the test clip showed the expected color for each of the four settings. The tests demonstrate working filters but do not cover the two output requirements above. See the [reproduction steps](log.md#independent-review).
