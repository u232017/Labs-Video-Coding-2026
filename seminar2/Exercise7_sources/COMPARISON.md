# Seminar 2 Exercise 7 implementation comparison

The initial `POST /video/motion-vectors` endpoint accepted an H.264 upload and returned an annotated MP4. FFmpeg exported block and motion information from the decoder. The `codecview=block=1:mv=pf+bf+bb` filter drew block outlines, forward prediction vectors from P- and B-frames, and backward prediction vectors from B-frames. This made the encoder's predictions visible, but some pans, push-ins, and pull-backs showed few arrows because the stored vectors describe how the encoder predicted blocks.

| Issue observed | Correction in the final implementation |
|---|---|
| Camera movement sometimes produced few or no arrows. | The endpoint now estimates motion from decoded pixels. Pyramidal Lucas–Kanade tracks features between sampled frames, and RANSAC fits a shared translation, rotation, and scale from those tracks. OpenCV's dense optical flow adds local detail in textured regions. Yellow arrows show motion shared across the scene, and cyan arrows show local motion. |
| An intermediate FFmpeg block-matching implementation hit the five-minute timeout. The faster search that followed still missed some camera movement. | The final pipeline samples 384×216 grayscale frames at 10 per second and compares frames 200 ms apart once enough samples are available. The longer interval makes slow movement easier to see. The app draws arrows in batches and applies the overlay at the source resolution. Analysis and rendering share a five-minute processing budget. |
| An intermediate optical-flow version produced an MP4 with no visible arrows in the user's run. The cause was unconfirmed. | The app replaced subtitle-based drawing with transparent PNG overlays drawn by OpenCV and composited directly into the video by FFmpeg. |
| Arrows could start away from the block centers, and the first aligned grid was too coarse. | The app now draws the grid and arrows using the same coordinates, with at most one arrow starting at each cell center. The grid uses 16×16 cells when the longest side is at most 2,048 pixels, then groups cells in larger multiples of 16. At 1920×1080, the grid has 120 columns and 68 rows, including a partial bottom row. |

The final grid is aligned to 16-pixel boundaries. A pan typically produces arrows pointing in a common direction, a zoom-in produces arrows that spread outward, and a zoom-out produces arrows that point inward. The app draws scene-wide arrows only when enough reliable features are spread across the image. Cells can remain empty when their estimated movement is too small or there is too little texture to estimate local motion.

Local checks verified the pan and zoom directions, visible arrows in exported MP4s, and centered arrows on the fine grid. The final implementation processed a 30-second 1080p clip in about 49 seconds locally and preserved all 900 video frames and the audio. Longer clips can still reach the five-minute deadline.

[Exercise prompts](PROMPTS.md) · [Optical-flow implementation](../s1_refactor/services/optical_flow.py) · [Video processing pipeline](../s1_refactor/services/video_motion_estimation.py)
