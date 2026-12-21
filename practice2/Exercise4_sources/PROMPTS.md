# Practice 2 · Exercise 4 · Encoding Ladder

## My prompt

> Can you create an endpoint that generates an encoding ladder at 1080p, 720p, 480p and 360p? Reuse previous methods, choose the bitrates and explain your choices. Create the usual exercise folder and files.

## Agent response

We added **POST /video/encoding-ladder** to the [FastAPI app](../architecture/app/main.py). Upload a video to download a ZIP containing four MP4 files and a CSV listing the target settings.

### How did we reuse previous exercises?

The [ladder service](../architecture/services/videos/video_ladder.py) uses composition. It calls probe_metadata to read the display aspect ratio and resize_video to resize the original upload for each level. Codec Convert and Encoding Ladder also share the upload and download logic.

### Why these resolutions and bitrates?

We chose 700, 1,400, 2,800 and 5,000 kb/s to cover a range from constrained connections to full HD. The [ladder justification](Chosen%20ladder.md) explains the budget for each level and gives an example for a 2 Mb/s connection.

### What did we check?

All 65 tests passed locally. The new [API tests](../architecture/tests/test_api.py) check the ZIP, CSV, dimensions, video codec, frame counts, silent portrait input and missing or invalid uploads. A separate 1080p test verified audio and keyframe alignment. All four outputs retained 144 frames over six seconds, with keyframes at 0, 2 and 4 seconds.

### What are the limitations?

The short synthetic clip verifies the output structure and timing. It does not establish optimal quality for every source. By default, all levels are generated even when the input is smaller. Each encode has a 300-second timeout.


## Follow-up | Keep Video Resolution unchanged

> Why did you change video_resolution.py? Please leave it unchanged.

We initially extended resize_video to accept a target bitrate. We restored the original file and moved the bitrate, padding and keyframe settings into video_ladder.py. The endpoint still reuses the download workflow from Codec Convert.

## Follow-up | Reuse Video Resolution

> Can the ladder call the existing resize_video function without changing it?

Yes. The ladder imports resize_video from video_resolution.py. It copies the audio into each temporary MKV and applies the target bitrate in a second video encode. This preserves the original function at the cost of extra processing time and possible compression loss.

## Follow-up | Interactive settings

> Can I choose the resolution and bitrate interactively?

We added two optional controls to the same Swagger endpoint. Select one or more resolutions and enter one video bitrate per level in kb/s. Leave both empty for the original four levels. The service passes only the selected dimensions to resize_video and records the chosen targets in ladder.csv.

## Follow-up | Per-title encoding

> Why would a cartoon like Big Buck Bunny need a different ladder than a football match?

We compared how motion and fine textures affect compression. The [chosen ladder](Chosen%20ladder.md#per-title-encoding) explains how to test whether a title needs different targets.
