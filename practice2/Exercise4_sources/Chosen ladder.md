# Practice 2 · Exercise 4 · Chosen ladder

Upload one video to **POST /video/encoding-ladder**. The download is a ZIP containing the selected H.264 MP4 files and a `ladder.csv` with their dimensions and target video bitrates.

## Ladder and justification

We designed this ladder for 16:9 video at roughly 24–30 fps. The lowest level keeps playback possible on a limited connection. Each step up trades more data for more picture detail.

| File | Resolution | Target video bitrate | Why choose this level? |
| --- | --- | ---: | --- |
| 360p.mp4 | 640 × 360 | 700 kb/s | A small frame keeps the data budget low enough for a phone on a constrained connection. |
| 480p.mp4 | 854 × 480 | 1,400 kb/s | About 78% more pixels than 360p help small details remain legible. Doubling the bitrate gives those pixels room without requiring 720p bandwidth. |
| 720p.mp4 | 1280 × 720 | 2,800 kb/s | A useful HD option for laptops. It delivers two thirds of the vertical resolution of 1080p with 56% of its video bitrate. |
| 1080p.mp4 | 1920 × 1080 | 5,000 kb/s | The highest level preserves full HD detail on larger screens when the source has that detail and the connection can sustain it. |

The targets increase by about 1.8–2× per step. This gives a player a meaningful reduction in traffic each time it drops a level. For example, on a sustained 2 Mb/s connection, 480p plus 128 kb/s of AAC audio targets about 1.53 Mb/s before overhead. The 720p video alone would exceed that connection.

These are starting points for H.264. A high-motion sports clip may need more bits than a static interview. The encoder can vary the rate with scene complexity. We cap the nominal peak at 120% of the target and use a buffer of two seconds of target video data.

## Per-title encoding

Why might Big Buck Bunny and a football match need different ladders?

During a quiet shot in Big Buck Bunny, the background can stay almost unchanged while a character moves. The encoder can reuse much of the previous frame. In a football match, the camera follows the ball across textured grass while players move in different directions. At the same bitrate, fine details such as jersey numbers may blur.

The difference depends on the footage. Fur, leaves and fast action can also make an animated scene demanding. To choose a ladder for each title, we would encode representative scenes at several bitrates per resolution, compare VMAF at a common display size and inspect motion and fine detail. We could then drop levels that use more bandwidth without a visible improvement.

The table gives default targets. We have not measured separate ladders for these two titles. The local 320 × 180 BBB sample cannot demonstrate the benefit of native HD detail.

## Choosing levels in Swagger

Open [Encoding Ladder](http://127.0.0.1:8004/docs#/Video/encoding_ladder_video_encoding_ladder_post) and click **Try it out**. Leave both settings empty for the full ladder, or select resolutions and enter one bitrate per level in the same order. For example, select 720p and 360p, then enter 2200 and 600 as separate items. Upload the video and click **Execute** to download the ZIP.
