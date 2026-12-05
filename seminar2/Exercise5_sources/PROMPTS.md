# Seminar 2 Exercise 5 prompts and answers

## 1. Package a video with three audio tracks

**User**

> Cut BBB into a 20 seconds video. Export its audio as AAC mono, as MP3 stereo with a lower bitrate, and as AC3. Package the video + the 3 audio tracks in a single .mp4 with FFmpeg. I want a new endpoint, as well as a ffprobe file as the output, showing 4 tracks

**Assistant**

Added `POST /video/bbb/audio-tracks` to Seminar 2. It returns a ZIP containing one 20-second MP4 and its FFprobe JSON report.

I generated both files and verified that all four tracks decode:

| Track | Format | Audio bitrate |
|---|---|---|
| 1 | H.264 video | |
| 2 | AAC mono | 96 kb/s target |
| 3 | MP3 stereo | 64 kb/s |
| 4 | AC-3 5.1 | 384 kb/s |

[Download the MP4](/C:/Users/carle/source/repos/Labs-Video-Coding-2026/seminar2/Exercise5_sources/BigBuckBunny_20s.mp4) · [Open the FFprobe report](/C:/Users/carle/source/repos/Labs-Video-Coding-2026/seminar2/Exercise5_sources/BigBuckBunny_20s.ffprobe.json)

The workspace’s configured BBB source was missing, so I generated these files from a published 30-second excerpt. Big Buck Bunny is © 2008 Blender Foundation, licensed under CC BY 3.0. [Source excerpt](https://github.com/renesas-rz/media/tree/main/Big_Buck_Bunny) · [License and attribution](https://peach.blender.org/about/)

To use the endpoint with Compose, put your BBB source at `seminar2/bbb_mp4/BigBuckBunny_320x180.mp4`, rebuild the stack, then run:

```powershell
curl.exe --fail -X POST "http://127.0.0.1:8000/video/bbb/audio-tracks" -o BigBuckBunny_20s.zip
```

I verified the endpoint locally. The Docker build was not run.

## 2. Accept video uploads directly

**User**

> I want to be able to generate the sources files through the API, like I've done so far, by handing the files to it directly. Undo the changes that aren't relevant to that end, rewrite the code you've done if necessary

**Assistant**

`POST /video/bbb/audio-tracks` now accepts a video directly as a multipart upload. It returns a ZIP containing `video_20s.mp4` and `video_20s.ffprobe.json`. I removed the sample files I generated earlier.

After rebuilding the Seminar 2 app, upload your BBB file from PowerShell:

```powershell
$video = "C:\path\to\BigBuckBunny.mp4"
curl.exe --fail-with-body -F "video=@$video" "http://127.0.0.1:8000/video/bbb/audio-tracks" -o video_20s.zip
```

The upload needs at least 20 seconds of video and an audio track. I tested the upload locally and verified that the report shows four tracks: H.264 video, AAC mono, lower-bitrate MP3 stereo, and AC-3.

## 3. Rename the endpoint

**User**

> Rename everything that mentions BBB in this exercise to something regarding the three audio tracks

**Assistant**

Renamed the Exercise 5 endpoint to `POST /video/audio-tracks` and removed the BBB references from its code. Use `/video/audio-tracks` in Swagger or curl after rebuilding the app.

I verified that uploading a video to the renamed endpoint returns a ZIP containing the MP4 and an FFprobe report with four tracks: H.264 video, AAC mono, MP3 stereo, and AC-3.
