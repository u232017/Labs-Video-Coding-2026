# Seminar 2 Exercise 3 prompts and answers

## 1. Create a video chroma subsampling endpoint

**User**

> Create an endpoint to change the chroma subsampling of a video

**Assistant**

Added `POST /video/chroma` to the Seminar 2 app. Upload a video in the multipart field `video` and set `sampling` to `4:4:4`, `4:2:2`, or `4:2:0`. The endpoint returns an H.264 MP4 and keeps the first audio track, if present, by encoding it as AAC. FFmpeg pads odd dimensions when the requested sampling requires it.

After rebuilding the app, try the endpoint in [Swagger UI](http://127.0.0.1:8000/docs) or run this in PowerShell.

```powershell
curl.exe --fail -F "video=@input.mp4" "http://127.0.0.1:8000/video/chroma?sampling=4%3A2%3A0" -o chroma.mp4
```

Verified all three pixel formats with FFprobe, checked that invalid inputs return `422`, and tested HTTP forwarding to a local FFmpeg worker. The Docker build was not run.

## 2. Playback compatibility for 4:4:4 and 4:2:2

**User**

> I can't open the 4:4:4 and 4:2:2 versions of the video I send to the chroma converter. It says it uses a codec configuration that isn't allowed. Is this an error introduced by the code, or an outcome that makes sense?

**Assistant**

This is an expected playback compatibility issue. The converter produces H.264 MP4s using the requested chroma format. The `4:2:2` and `4:4:4` outputs use H.264 profiles that some players can’t decode. For example, Windows Media Foundation’s built-in H.264 decoder supports `4:2:0` and monochrome. [Microsoft’s H.264 decoder documentation](https://learn.microsoft.com/en-us/windows/win32/medfound/h-264-video-decoder#format-constraints)

For Exercise 3, keep the original exports for your file-size comparison. Try opening them in VLC, or check a file’s profile and pixel format directly with FFprobe:

```powershell
ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,profile,pix_fmt -of default=noprint_wrappers=1 .\chroma-444.mp4
```

Expect `yuv444p` for the `4:4:4` export and `yuv422p` for the `4:2:2` export. I verified those formats on test clips when implementing the endpoint. Your downloaded files still need their own check.

## 3. Differences between chroma formats

**User**

> What's the difference between the different chroma formats?

**Assistant**

Chroma formats control how much **color detail** a video stores. All three keep one luma (brightness) sample per pixel. The difference is how many pixels share the two color components, Cb and Cr.

| Format | Color sampling | Cb and Cr samples per 2×2 block |
|---|---|---|
| **4:4:4** | Every pixel gets its own color samples. | 4 of each |
| **4:2:2** | Two neighboring pixels share color samples horizontally. Each row keeps its own samples. | 2 of each |
| **4:2:0** | All four pixels in a 2×2 block share color samples. | 1 of each |

The difference is easiest to see around **sharp color edges**, such as small red text on a dark background. In ordinary footage it can be subtle, since our eyes are generally more sensitive to brightness detail than to color detail.

For your lab, fewer color samples mean less raw data, but the **compressed MP4 sizes can vary** with the clip and encoder. Also, if your source was already `4:2:0`, exporting it as `4:4:4` fills in extra samples by interpolation. It can’t recover color detail that was discarded earlier.

