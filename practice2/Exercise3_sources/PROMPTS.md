# Practice 2 · Exercise 3 · Codec Wars

## My prompt

> How do VP8, VP9, H.265 and AV1 compare on the same 20-second clip at the same target bitrate? Measure encoding time, file size and VMAF. Include a table and a chart. Leave the final reflection for me to write.

## Agent response

We encoded [BBB_1080p60_20s.mp4](../bbb_mp4/BBB_1080p60_20s.mp4) as four video-only MKV files. Each encoder used two passes, eight requested threads, a 120-frame GOP limit and a 5,000 kb/s video target. We measured wall time from the start of the first pass through the end of the second, excluding VMAF and plotting.

| Codec | FFmpeg encoder | Settings |
| --- | --- | --- |
| VP8 | libvpx | good, cpu-used 5, auto-alt-ref 1 |
| VP9 | libvpx-vp9 | good, cpu-used 5, row-mt 1, tile-columns 2 |
| H.265 | libx265 | fast |
| AV1 | libaom-av1 | cpu-used 8, row-mt 1, tiles 2x2 |

## Follow-up | Separate figures

> Can you save the table and chart as two images and correct the labels?

The [table](table.png) reports file sizes, measured video rates, times and mean VMAF. The [chart](chart.png) compares times and tracks quality over 20 one-second intervals. Both figures use the Full HD clip settings.

## Follow-up | When is AV1 worth it?

> Can you suggest a starting point for the comparison?

Compared with H.265, AV1 scored 1.15 VMAF points higher and took 147.12 seconds longer to encode. Its file was 117,611 bytes larger. A single target bitrate cannot establish bandwidth savings at equal quality. The [analysis](ANALYSIS.md) retains the student's own reflection.
