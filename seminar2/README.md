# Seminar 2

The Seminar 2 FastAPI app uses FFmpeg and FFprobe to convert videos, inspect their metadata, and visualize how they are encoded. The [Exercise 1 comparison](Exercise1_sources/COMPARISON.md) covers the lab guides generated with and without repository context.

## Start the application

Start Docker Desktop and wait for its engine to be ready. Run this command in PowerShell from the repository root.

```powershell
docker compose -p seminar2 -f seminar2/s1_refactor/compose.yaml up --build -d --wait
```

Open [Swagger UI](http://127.0.0.1:8000/docs) to try the endpoints. To check that the API is responding, run:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

The response should show `status: ok`. Seminar 2 uses port `8000`, so stop any other lab stack using that port first.

## Stop the application

Run this from the same directory to stop and remove the Seminar 2 containers.

```powershell
docker compose -p seminar2 -f seminar2/s1_refactor/compose.yaml down
```

## Seminar 2 endpoints

The video exercises appear under **Video** in Swagger. The two Exercise 10 implementations appear under **AI Check**. Each route uses `POST` and accepts uploads through a multipart field named `video`.

| Exercise | Route | What it returns |
|---|---|---|
| 2 · Video resolution | `/video/resolution` | An MP4 resized to the selected resolution. The default is `640x360`. |
| 3 · Chroma subsampling | `/video/chroma` | An MP4 re-encoded as `4:4:4`, `4:2:2`, or `4:2:0`. |
| 4 · Video metadata | `/video/metadata` | JSON with the codec, profile, level, dimensions, bitrates, average FPS, pixel format, and duration. |
| 5 · Audio tracks | `/video/audio-tracks` | A ZIP with a 20-second MP4 and an FFprobe report. The MP4 contains one video track and three audio tracks in AAC mono, lower-bitrate MP3 stereo, and AC-3. Use a clip with audio and at least 20 seconds of footage. |
| 6 · MP4 tracks | `/video/tracks` | JSON with the track count and the index, type, and codec of each track. |
| 7 · Motion vectors | `/video/motion-vectors` | An annotated MP4 from an H.264 upload. Yellow arrows show scene motion and cyan arrows show local motion. The arrows start at grid cell centers. |
| 8 · YUV histogram | `/video/yuv-histogram` | An MP4 with side-by-side Y, U, and V histograms for each frame. |
| 9 · GOP inspection | `/video/gop` | JSON with the frame-type sequence and each frame's type and encoded size in bytes. |
| 10 · Gemini 4 Neon | `/ai-check/video/metadata/gemini` | A flat video metadata summary that includes the upload filename. |
| 10 · Claude Sonnet 5.5 | `/ai-check/video/metadata/claude` | Grouped container, video, and audio metadata. Set `raw=true` to see the full FFprobe report. |

For Exercise 2, you can leave the upload blank if you have placed `BigBuckBunny_320x180.mp4` in `seminar2/bbb_mp4/`. The app also saves resized copies to `seminar2/video_outputs/`.

## Try a video upload

In Swagger, expand an endpoint, select **Try it out**, choose a video, and select **Execute**. To inspect video metadata from PowerShell, replace the example path with the path to your clip.

```powershell
$video = "C:\path\to\video.mp4"
curl.exe --fail-with-body -F "video=@$video" "http://127.0.0.1:8000/video/metadata"
```
