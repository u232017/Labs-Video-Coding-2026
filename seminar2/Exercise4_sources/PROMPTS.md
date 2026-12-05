# Seminar 2 Exercise 4 prompts and answers

## 1. Create a video metadata endpoint

**User**

> Create an endpoint that reads a video and returns at least 5 relevant data. Use ffprobe with JSON output: codec, profile/level, bitrate, fps, pix_fmt, duration...

**Assistant**

Added `POST /video/metadata` to the [Seminar 2 app](../s1_refactor/app/main.py). It uses FFprobe’s JSON output to report the codec, profile, level, width, height, video and container bitrates, average FPS, pixel format, and duration. Unavailable values are returned as `null`.

Rebuild the Seminar 2 stack so the containers include FFprobe, then upload a video from PowerShell:

```powershell
curl.exe --fail -F "video=@input.mp4" "http://127.0.0.1:8000/video/metadata"
```

Verified metadata on a real MP4, `422` responses for invalid and audio-only uploads, and HTTP forwarding to a local worker. The Docker build was not run.

## 2. Troubleshoot the video upload

**User**

```text
PS C:\Users\carle\source\repos\Labs-Video-Coding-2026> curl.exe --fail -F "video=@input.mp4" "http\://127.0.0.1:8000/video/metadata"        \
curl: (26) Failed to open/read local data from file/application
```

**Assistant**

`curl: (26)` means curl couldn’t read the local upload file. I checked the repository root and `input.mp4` isn’t there. Use the full path to your video, write `http://` without a backslash, and leave off the trailing `\`.

```powershell
$video = "C:\Users\carle\Downloads\your-video.mp4"
Test-Path -LiteralPath $video
curl.exe --fail-with-body -F "video=@$video" "http://127.0.0.1:8000/video/metadata"
```

Replace the example path with your actual video path. `Test-Path` should return `True` before you run curl.
