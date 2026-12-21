# Practice 2 · Exercise 3 · Codec Wars

## My prompt

> How do VP8, VP9, H.265 and AV1 compare when encoding the same 20 seconds of Big Buck Bunny at the same target bitrate? Measure encoding time, file size and VMAF with FFmpeg's `libvmaf`. Include a table, a chart and notes for each codec. Leave the final reflection on when AV1 is worth it for me to write.

## Agent response

We encoded **02:00–02:20** of Big Buck Bunny in two passes at **200 kb/s**. All four encoders used the same reference frames. We saved each video as an MKV without audio and timed both encoding passes together. We measured VMAF separately.

**VP8 was the fastest** at 1.91 seconds. **AV1 scored highest** with a mean VMAF of 96.17. VP9 produced the smallest file, but its actual bitrate was 191.75 kb/s, about 4.1% below target.

FFprobe confirmed that each video contained 480 frames at 320 × 180 and 24 fps. Each VMAF run returned one score per frame. The [analysis](ANALYSIS.md) includes the lowest-scoring second for each codec.

## Follow-up | Table and chart

> What is the difference between the table and the chart? Can you save them as separate images?

We split the comparison into two images and linked both in [ANALYSIS.md](ANALYSIS.md).

- The [table](table.png) lists encoding time, file size, actual bitrate and mean VMAF for each codec.
- The [chart](chart.png) compares encoding times with bars and shows how quality changes over the clip with lines. Each point averages 24 frames.

## Follow-up | Image labels

> Can you fix the question marks in the images?

We corrected the time range **02:00–02:20**, the resolution **320 × 180** and the chart label **0–19**. We checked both figures for stray question marks and verified that the VMAF scores matched the table.

## Follow-up | When is AV1 worth it?

> Can you suggest a starting point for my own answer and include this exchange in PROMPTS.md?

We suggested comparing AV1 with H.265. Their files differed by only **46 bytes**. AV1 gained **1.22 VMAF points** and took **7.75 seconds longer** to encode.

Would that extra time matter as much for a video encoded once and watched thousands of times as it would for a video that needs to be ready immediately? This single test cannot establish how much bandwidth AV1 would save at equal quality.
