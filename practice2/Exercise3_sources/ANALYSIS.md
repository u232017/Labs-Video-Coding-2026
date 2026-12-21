# Codec Wars | Full HD at 60 fps

We compared the same 20 seconds of Big Buck Bunny (02:00–02:20) at 1920 × 1080 and 60 fps. All four encoders targeted **5,000 kb/s** in two passes. The laptop ran on AC power in Best performance mode. We timed both passes together and measured quality separately with FFmpeg libvmaf.

![Encoding time, file size, actual video bitrate and mean VMAF](table.png)

**AV1** had the highest mean VMAF (96.75). **VP8** finished first (25.731 s), while **AV1** took the longest (214.833 s).

![Encoding time and one-second VMAF averages](chart.png)

## Measurements by codec

Each point averages 60 frames. The last column identifies the lowest one-second average within the clip. Second 0 corresponds to 02:00 in the source.

| Codec | Time (s) | File size (bytes) | Video (kb/s) | Mean VMAF | Lowest one-second VMAF |
| --- | ---: | ---: | ---: | ---: | ---: |
| VP8 | 25.731 | 12,472,254 | 4,984.88 | 92.67 | 90.16 at 19–20 s |
| VP9 | 157.182 | 12,630,117 | 5,048.16 | 95.92 | 93.95 at 04–05 s |
| H.265 | 67.710 | 12,367,063 | 4,941.84 | 95.60 | 94.85 at 16–17 s |
| AV1 | 214.833 | 12,484,674 | 4,989.96 | 96.75 | 96.04 at 18–19 s |

Compared with H.265, AV1 scored 1.15 VMAF points higher and took 147.12 seconds longer to encode. Its file was 117,611 bytes larger.

The smallest file was H.265 at 12,367,063 bytes. File sizes include MKV overhead. Video rates use only compressed video packets. The comparison covers one clip and one timed run per encoder, so the results depend on the presets and machine load. The reference was already compressed in H.264.

## When is AV1 worth it?

As we can see, it is the one that has the highest quality, but it is also the one that takes the most time. So we think it is worth it when you need more quality and it is not necessary to have the information as early as possible, for example, films, Netflix or YouTube videos. In contrast, for live streams or video calls, the most important thing is time and not quality, so we think it is not worth it for that.
