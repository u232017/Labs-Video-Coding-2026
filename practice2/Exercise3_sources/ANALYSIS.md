# Codec Wars | Analysis

![Codec results for Big Buck Bunny](table.png)

![Encoding time and VMAF by second](chart.png)

## Measurements by codec

All four encoders targeted 200 kb/s. FFmpeg libvmaf scored 480 frames per encode against the same source clip. Each point in the chart averages 24 frames.

- **VP8** finished in 1.909 s. Its lowest one-second VMAF was 88.92 in the final second.
- **VP9** produced the smallest file and took 19.706 s. Its actual bitrate was 4.1% below target. Its lowest one-second VMAF was 91.16 at 02:03.
- **H.265** finished in 8.981 s. Its lowest one-second VMAF was 93.65 at 02:06.
- **AV1** reached a mean VMAF of 96.17. Its lowest one-second score was 95.24 at 02:05. Compared with H.265, it gained 1.22 VMAF points and took 7.75 additional seconds. The files differed by 46 bytes.

## When is AV1 worth it?

As we can see, it is the one that has the highest quality, but it is also the one that takes the most time. So we think it is worth it when you need more quality and it is not necessary to have the information as early as possible, for example, films, Netflix or YouTube videos. In contrast, for live streams or video calls, the most important thing is time and not quality, so we think it is not worth it for that.
