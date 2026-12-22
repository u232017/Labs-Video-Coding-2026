# Color effects

## Verification

Command:

```sh
docker compose -f practice2/architecture/compose.yaml run --build --rm --no-deps api python -m pytest --no-cov -q practice2/architecture/tests/test_api.py -k 'color_effect or resolution_can_apply_effect'
```

Result: 10 passed. Tests exercised `original`, `sepia`, `black-and-white` and `negative` on both image and video inputs, plus unsupported-value errors.

The video test generated a 1-second, 2 fps, 64 × 48 red MP4. All four outputs were readable WebM/VP8 files at 64 × 48 with two frames. Pixel checks on both decoded frames verified grayscale channels within 5 levels, cyan for negative, red > green > blue for sepia, and the original red appearance. A separate resize-plus-negative request produced an MP4 at the requested 160 × 90.

The image test used a 32 × 24 PNG and confirmed a 32 × 24 PNG response; the original pixels remained identical. The three filters were checked for their expected channel values.

Manual FFprobe check of the sepia WebM reported `codec_name=vp8`, `width=64`, `height=48` and `duration=1.000000`. Generated media remained in temporary directories.

## UI follow-up

Added a dedicated **Color effects** processing mode with separate effect and output-codec controls; Codec converter no longer includes effects. The mode is stored with browser history records and restored with its selected values. The focused frontend/API checks pass (12 tests).

## UI clarification

The three processing modes are displayed in one row. Color effects no longer offers or accepts codec selection; it applies the effect to the uploaded video and retains its container and codec when supported. The effect selection remains restorable from browser history. The focused checks cover the three-column CSS rule, the absence of a codec control and API parameter, and all four effects while preserving H.264/MP4 input.

Command:

From `practice2/architecture`:

```sh
docker build -t practice2-api-test -f Dockerfile.api .
docker run --rm practice2-api-test python -m pytest --no-cov -q practice2/architecture/tests/test_api.py -k 'frontend_is_served_with_its_assets or frontend_covers_the_api_post_routes or video_color_effects or color_effects_reject_unsupported'
```

Result: 8 passed. The video tests verified H.264/MP4 and VP8/WebM inputs retain their original format. Python and JavaScript syntax checks also passed.

## Full suite

The complete Practice 2 suite reported 83 passed and 2 failed (85.37% coverage, above the 70% threshold). Both failures were the existing `test_stream_ladder_serves_hls_and_mp4_bundle` cases: requests for nested rendition playlists returned HTTP 404. The HLS stream route and asset-serving route were not changed for this task.
