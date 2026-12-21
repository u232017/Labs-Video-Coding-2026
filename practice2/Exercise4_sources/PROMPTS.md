# Practice 2 · Exercise 4 · Encoding Ladder

## My prompt

> Can you create an endpoint that generates an encoding ladder at 1080p, 720p, 480p and 360p? Reuse previous methods, choose the bitrates and explain your choices. Create the usual exercise folder and files.

## Agent response

We added **POST /video/encoding-ladder** to the [FastAPI app](../architecture/app/main.py). Upload a video to download a ZIP containing four MP4 files.

### How did we reuse previous exercises?

The [ladder service](../architecture/services/videos/video_ladder.py) uses composition. It calls probe_metadata for the display aspect ratio and shares [resize_output](../architecture/services/videos/video_resolution.py) with the single-resolution endpoint. One FFmpeg process scales and encodes all four outputs directly from the upload. Codec Convert and Encoding Ladder also share the upload and download logic.

### Why these resolutions and bitrates?

We chose 700, 1,400, 2,800 and 5,000 kb/s to cover a range from constrained connections to full HD. The [ladder justification](Chosen%20ladder.md) explains the budget for each level and gives an example for a 2 Mb/s connection.

### What did we check?

The fixed ladder was tested locally. The new [API tests](../architecture/tests/test_api.py) check the ZIP, dimensions, video codec, frame counts, silent portrait input and missing or invalid uploads. A separate 1080p test verified audio and keyframe alignment. All four outputs retained 144 frames over six seconds, with keyframes at 0, 2 and 4 seconds.

### What are the limitations?

The short synthetic clip verifies the output structure and timing. It does not establish optimal quality for every source. All levels are generated even when the input is smaller. The entire FFmpeg command has a 30-minute timeout. The ultrafast preset prioritizes encoding speed and may reduce quality at the same bitrate.


## Follow-up | Keep Video Resolution unchanged

> Why did you change video_resolution.py? Please leave it unchanged.

We initially extended resize_video to accept a target bitrate. We restored the original file and moved the bitrate, padding and keyframe settings into video_ladder.py. The endpoint still reuses the download workflow from Codec Convert.

## Follow-up | Reuse Video Resolution

> Can the ladder call the existing resize_video function without changing it?

An earlier version called resize_video, then encoded each intermediate file again to set the bitrate. That approach timed out on a long upload. The final version shares the output settings with video_resolution.py and removes the intermediate files.

## Follow-up | Fixed ladder

> Can you remove the interactive settings and download all four resolutions together?

The endpoint accepts one video upload and returns a ZIP containing only 1080p.mp4, 720p.mp4, 480p.mp4 and 360p.mp4. The API tests check that Swagger exposes no query controls.

## Follow-up | Per-title encoding

> Why would a cartoon like Big Buck Bunny need a different ladder than a football match?

We compared how motion and fine textures affect compression. The [chosen ladder](Chosen%20ladder.md#per-title-encoding) explains how to test whether a title needs different targets.


## Follow-up | Avoid the timeout

> Can you set the resolution and bitrate together so each level is encoded only once?

The server logged HTTP 504. We replaced eight sequential encodes with one FFmpeg command that reads the input once and produces four H.264 outputs. The API test checks that one command includes all four filters and target bitrates.


## Follow-up | Optional bitrate in Video Resolution

> Can you change Video Resolution to let me choose the bitrate and reuse it in the ladder?

Both endpoints use resize_output for scaling and bitrate control. In POST /video/resolution, set bitrate in kb/s or leave it empty for automatic quality. The ladder retains four fixed targets.

The single-process benchmark before extracting the shared helper returned HTTP 200 in 188.16 seconds for the complete 320 ? 180 Big Buck Bunny clip. FFprobe confirmed 14,315 frames, 596.46 seconds and AAC audio in all four files. The measured video rates were 4974, 2783, 1390 and 697 kb/s from 1080p to 360p. After extracting the helper, both routes returned HTTP 200 with a six-second test upload. A 1280 ? 720 request targeting 2200 kb/s averaged 2323 kb/s. Short clips can differ from their target.
