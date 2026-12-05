# Seminar 2 Exercise 6 prompts and answers

## 1. Inspect the tracks in an MP4

**User**

> Create an endpoint that reads an MP4 and says how many tracks it contains and the type and codec of each track.

**Assistant**

Added `POST /video/tracks` to Seminar 2. Upload an MP4 in the `video` field, and the endpoint returns the total track count plus each track’s index, type, and codec as JSON.

```powershell
curl.exe --fail-with-body -F "video=@C:\path\to\video.mp4" "http://127.0.0.1:8000/video/tracks"
```

I verified that a four-track MP4 reports one H.264 video track and three audio tracks (AAC, MP3, and AC-3). Invalid uploads return `422`.
