# Practice 2 · Exercise 7 · Color Effects

## My prompt

> Add an endpoint to the Monster API to apply original, sepia, black-and-white or negative effects to a full video. Preserve the requested resolution and output format, keep original as the default, and add a color-effects mode to the Practice 2 workbench.

## Changes

`POST /video/resolution` accepts the `effect` query parameter. FFmpeg applies it to every frame in the same encode that scales the video to the requested resolution. The output remains H.264/MP4 with the existing audio handling, bitrate option and progress reporting.

The Practice 2 workbench has a **Color effects** mode with selectors for all four effects and the output resolution. The default effect is original.

## Verification

See the [verification log](log.md) for the API, FFprobe, frontend and test results.
