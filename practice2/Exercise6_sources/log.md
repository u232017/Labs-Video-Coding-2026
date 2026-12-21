# Exercise 6 verification log

## Test source and commands

The frontend was tested against a locally running Practice 2 Uvicorn instance. The synthetic source was generated with FFmpeg using the same parameters for the browser demo and the media verification.

```powershell
ffmpeg -v error -f lavfi -i "testsrc2=s=320x180:r=15:d=6" -f lavfi -i "sine=d=6" -c:v libx264 -c:a aac demo.mp4
ffprobe -v error -show_streams -show_format -of json demo.mp4
```

The inspected source had H.264 video at 320×180, 15 fps, 90 frames and AAC audio. Temporary files and generated media from these checks were kept outside Git.

## Observed results

| Output | Video codec | Dimensions | Frame rate | Reported frame count | Audio codec |
|---|---|---|---|---|---|
| Source | H.264 | 320×180 | 15 fps | 90 | AAC |
| VP8 download | VP8 | 320×180 | 15 fps | Unavailable in stream metadata | Opus |
| 360p | H.264 | 640×360 | 15 fps | 90 | AAC |
| 480p | H.264 | 854×480 | 15 fps | 90 | AAC |
| 720p | H.264 | 1280×720 | 15 fps | 90 | AAC |
| 1080p | H.264 | 1920×1080 | 15 fps | 90 | AAC |

These values were verified with FFprobe on the downloaded WebM and the four MP4 files extracted from the downloadable ZIP. The ladder's frame counts, codecs and resolutions matched the expected output. During a separate ladder request, the progress endpoint returned measured FFmpeg encoding progress of 86% and 100%.

The Chrome test used a real upload and the returned media. It loaded VP8 video, completed the WebM download, loaded an HLS playlist, and observed decoded video heights of 360 and 1080 after manual quality selection. The ZIP download completed and no JavaScript exceptions occurred. The adaptive player also offers an automatic selection mode. The test did not simulate changing network conditions.

![The frontend displaying the 1080p HLS rendition and completed processing status](DEMO.png)

## Automated tests

```powershell
python -B -m pytest -q -c practice2/architecture/pytest.ini practice2/architecture/tests
```

The suite returned 64 passed and 84.52% coverage after rerunning with a fresh temporary directory. The first run could not access the default pytest temporary directory. New tests cover frontend assets, progress reporting, and HLS playlists, segments and ZIP downloads for uploads with and without audio. The live browser test and the automated tests used the repository's pinned Python dependencies. Docker startup after the changes remains unverified.

## Follow-up verification · All API workspaces

The updated frontend was tested in Chrome against a local Practice 2 API with a generated PNG and synthetic MP4s. All 15 previous tools completed through their respective frontend forms. The checks included the RGB-to-YUV result, resized image dimensions, JSON reports, video responses, and the audio-track ZIP download. The Practice 2 workspace completed codec playback, direct MP4 bundle download and adaptive HLS playback. A missing default Big Buck Bunny source produced the expected error in the interface, and the home and image workspace fitted a 390-pixel mobile viewport.

The updated full test suite returned 65 passed with 84.52% coverage. Its frontend contract test checks the documented POST routes against their frontend operations.

![The updated workspace selection page](HOME.png)

![Video metadata result in the Video workspace](VIDEO_TOOLS.png)
