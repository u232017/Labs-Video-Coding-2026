# Practice 2 · Exercise 4 · Chosen ladder

Upload one video to **POST /video/encoding-ladder**. The download is a ZIP containing four H.264 MP4 files.

## Why did we choose four resolutions?

We chose **360p, 480p, 720p and 1080p** for 16:9 H.264 video at 24–30 fps. We wanted a small version for limited connections and a Full HD version for larger screens. The two middle levels let viewers keep more detail when their connection cannot sustain 1080p.

Without 480p, a viewer on a 2 Mb/s connection would have to drop from 720p all the way to 360p. Without 720p, a viewer with 4 Mb/s would be limited to 480p. Four levels cover both cases while keeping the number of files manageable. Each extra level would require another encode and more storage.

## Why did we choose these bitrates?

We aimed to roughly double the video bitrate at each step. This gives higher resolutions more data for fine detail and saves about half the video traffic when a player drops one level. We also allowed for 128 kb/s of AAC audio when present.

| Resolution | Video target | With audio | Reason for this target |
| --- | ---: | ---: | --- |
| 640 × 360 | 700 kb/s | 828 kb/s | We wanted the lowest level to fit within 1 Mb/s on average. Choosing 700 leaves 172 kb/s after audio for overhead and fluctuations. |
| 854 × 480 | 1,400 kb/s | 1,528 kb/s | This frame has 78% more pixels than 360p. Doubling the video budget gives the encoder room for that detail while leaving 472 kb/s on a 2 Mb/s connection. |
| 1280 × 720 | 2,800 kb/s | 2,928 kb/s | Moving to HD more than doubles the pixel count. Doubling the bitrate again keeps the total just below 3 Mb/s, with room for variation on a 4 Mb/s connection. |
| 1920 × 1080 | 5,000 kb/s | 5,128 kb/s | Full HD has 2.25 times as many pixels as 720p. We gave it 79% more video data and stopped at 5,000 instead of doubling to 5,600. That saves 600 kb/s, or about 270 MB per hour, at the highest level. |

These figures are average targets before network overhead. For example, at 360p the configured video rate limit is 840 kb/s. Adding audio brings that to 968 kb/s, so a connection averaging 1 Mb/s could still struggle during peaks.

## What did we measure?

On the full Big Buck Bunny clip, FFprobe measured **697, 1,390, 2,783 and 4,974 kb/s** from 360p to 1080p. All four averages were within 1% of their targets. This checks how closely the encoder followed our settings. The source was only 320 × 180, so upscaling it cannot show whether 5,000 kb/s preserves enough detail for native Full HD. We would need a higher-resolution source and quality comparisons to establish that.

## Per-title encoding

Why might Big Buck Bunny and a football match need different ladders?

During a quiet shot in Big Buck Bunny, the background can stay almost unchanged while a character moves. The encoder can reuse much of the previous frame. In a football match, the camera follows the ball across textured grass while players move in different directions. At the same bitrate, fine details such as jersey numbers may blur.

The difference depends on the footage. Fur, leaves and fast action can also make an animated scene demanding. To choose a ladder for each title, we would encode representative scenes at several bitrates per resolution, compare VMAF at a common display size and inspect motion and fine detail. We could then drop levels that use more bandwidth without a visible improvement.

We used one fixed ladder for this exercise. We have not measured separate ladders for these two titles.

## Download the four videos

Open [Encoding Ladder](http://127.0.0.1:8004/docs#/Video/encoding_ladder_video_encoding_ladder_post), click **Try it out**, upload one video and click **Execute**. Use **Download file** to save the ZIP containing all four resolutions.
