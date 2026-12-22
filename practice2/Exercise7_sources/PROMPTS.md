# Practice 2 · Exercise 7 · Color Effects

## Implementation prompt recorded by the coding agent

The following prompt and implementation notes come from [PR #59](https://github.com/u232017/Labs-Video-Coding-2026/pull/59). The full requirements are in [issue #58](https://github.com/u232017/Labs-Video-Coding-2026/issues/58), including the requested codec and independent resolution handling.

> Add an endpoint to the Monster API to apply original, sepia, black-and-white or negative effects to a full video. Preserve the requested resolution and output format, keep original as the default, and add a color-effects mode to the Practice 2 workbench.

## Changes

`POST /video/resolution` accepts the `effect` query parameter. FFmpeg applies it to every frame in the same encode that scales the video to the requested resolution. The output remains H.264/MP4 with the existing audio handling, bitrate option and progress reporting.

The Practice 2 workbench has a **Color effects** mode with selectors for all four effects and the output resolution. The default effect is original.

## Verification

See the [verification log](log.md) for the API, FFprobe, frontend and test results.

## Independent review by OpenAI Codex

The student asked Codex to act as the second AI and document the review for Exercise 7. The following is a reproducible English version of that request.

> Review PR #59 against issue #58 independently of the implementing agent. Inspect the API, FFmpeg filters, workbench and tests. Run the full suite. Decode every frame of a short clip and check the effects, codec, container and dimensions. Report any gaps with reproducible evidence and recommend whether to merge. Leave the final decision to me.

Codex reviewed commit `8c993dd` and added the [review](REVIEW.md), [measurements](log.md#independent-review) and [decision document](README.md). No application code changed. The independent media check used a synthetic clip without audio. It covered the API locally and did not exercise the browser or Docker.
