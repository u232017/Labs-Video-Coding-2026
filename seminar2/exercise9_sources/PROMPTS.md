# Seminar 2 · Exercise 9 · GOP explorer

## Prompt

> Create an `exercise9_sources` folder for Exercise 9 and record the prompts used for the exercise in `PROMPTS.md`.
>
> - Add an endpoint that accepts a video upload and returns the frame type sequence (I, P, and B) in presentation order, along with the encoded size of each frame in bytes.
> - Encode the same Big Buck Bunny clip with different `-g` and `-bf` values. Keep the other encoding settings fixed so I can compare the effect of each option.
> - Save the comparison as JSON or a chart. Include a short summary of the frame counts by type and the file size for each run.
>
> I will write the required one-paragraph explanation myself, without AI.

## Results

The comparison includes the responses from `POST /video/gop` and a summary of all four encoding runs. The endpoint accepts a file in the multipart field `video`. The sequence and frame list are in presentation order. The `size_bytes` field contains the encoded frame size reported by FFprobe. [Comparison JSON](gop_comparison.json)

| `-g` | `-bf` | I frames | P frames | B frames | Encoded video bytes | MP4 file size (bytes) |
|---:|---:|---:|---:|---:|---:|---:|
| 48 | 2 | 5 | 140 | 95 | 325,019 | 327,982 |
| 48 | 3 | 5 | 123 | 112 | 318,371 | 321,726 |
| 120 | 2 | 2 | 141 | 97 | 284,549 | 287,508 |
| 120 | 3 | 2 | 123 | 115 | 275,390 | 278,757 |

At 24 fps, the tested GOP lengths of 48 and 120 frames correspond to 2 and 5 seconds. The `-bf` values allow up to two or three consecutive B-frames.

To reproduce the comparison, run this command from the repository root with each pair of values in the table and give each output file a unique name. Upload each MP4 to `/video/gop` using Swagger UI at `/docs`.

```powershell
ffmpeg -ss 20 -i seminar2/bbb_mp4/BigBuckBunny_320x180.mp4 -t 10 -map 0:V:0 -an -c:v libx264 -preset medium -crf 23 -pix_fmt yuv420p -sc_threshold 0 -g 48 -bf 2 bbb-g48-bf2.mp4
```
