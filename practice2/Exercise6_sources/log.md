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

## Monster Video Studio

The full local suite passed **67 tests** with **85.02% coverage**. Run from the repository root.

~~~powershell
python -m pytest -q -c practice2/architecture/pytest.ini practice2/architecture/tests --tb=short
python -m uvicorn practice2.architecture.app.main:app --host 127.0.0.1 --port 8000
~~~

Chrome checks on the local API covered the home page, workbench and Color workspace at 390 px with no horizontal overflow. The theme persisted after reload. The sample VP8 conversion returned a VMAF of 96.39. The comparison slider appeared over the two video layers and reopening the saved record restored playback. The ZIP preview decoded the 1080p rendition.

With the 20-second 1080p60 upload, cancelling AV1 stopped the job. The original 20-second browser wait was too short while the suite was running. A separate run with a longer browser timeout verified HLS playback at 360p, 1080p and 480p and removal of the local entry. The API tests compare individual MP4 downloads against the ZIP contents. Docker and other browsers were not tested.

### Previous seven-second sample

[Big Buck Bunny](https://peach.blender.org/) © 2008 Blender Foundation, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). The input was H.264 at 1920 × 1080, 60 fps, 20 seconds. Run these commands from practice2/architecture to reproduce the muted preview.

~~~powershell
ffmpeg -v error -ss 9 -i ../bbb_mp4/BBB_1080p60_20s.mp4 -t 7 -an -vf "fps=24,scale=960:540" -c:v libx264 -crf 24 -movflags +faststart app/frontend/bunny.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames:format=size -of csv=p=0 app/frontend/bunny.mp4
~~~

FFprobe confirmed the expected H.264 video at 960 × 540 and 168 frames. The sample occupies 550,621 bytes.

## Shared video controls

Run from the repository root with the local API available on port 8000.

~~~powershell
python -m pytest -q -c practice2/architecture/pytest.ini practice2/architecture/tests --tb=short
ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate,duration,nb_frames -of csv=p=0 practice2/bbb_mp4/BBB_1080p60_20s.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate,duration,nb_frames -of csv=p=0 practice2/video_outputs/video_640x360_6dec89102fef4e6bbb8290c8cf8929a8.mp4
~~~

The input and the unique resolution output both passed the 20 s, 60 fps, 1,200-frame and AAC checks. Dimensions changed from 1920 × 1080 to 640 × 360. Chrome reported the original dimensions and duration on Home, Practice 2 and Video.

The 20-second source was used for resizing, three-track packaging, codec conversion, HLS and motion cancellation. A six-second 1080p24 test upload completed chroma conversion, metadata, MP4 tracks, motion rendering, YUV histogram and GOP inspection. Chrome displayed VMAF 97.03 for the chroma test. A 390 px viewport had no horizontal overflow on the home, studio, Video or Color pages. The local suite passed 74 tests with 85.80% coverage. Tracked chroma requests run on the API's own FFmpeg process so the progress and cancellation state stays local. Docker was not run.

Chrome playback check with the same 20-second BBB file on both sides. Verified play, fullscreen, divider dragging, pause and synchronized seeking on resolution and chroma records. Motion hid Compare. Seminar 2 hid stored VMAF scores.
