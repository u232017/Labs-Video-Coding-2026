# Practice 2 · Exercise 6 · Frontend

## My prompt

> I'm on exercise 6, I need you to build a front end for the api.

## Agent response

The [video workbench](../architecture/app/frontend/index.html) is served by the Practice 2 FastAPI application at `/ui/`. It accepts a video upload, previews the source, converts it to VP8, VP9, H.265 or AV1, and plays and downloads the returned video.

The encoding ladder mode creates the four Exercise 4 renditions, packages them into an HLS stream using the Exercise 5 approach, and plays them in the same interface. The player supports automatic quality selection and manual switching between 360p, 480p, 720p and 1080p. A ZIP of the original encoded MP4 renditions is available to download.

### Changes

- Added the HTML, CSS and JavaScript frontend and included the pinned hls.js 1.6.13 player and its license.
- Reused the existing codec converter and its output metadata. The new GUI passes a progress ID to read FFmpeg's processed video time and displays upload, encoding, finalization and download status.
- Reused the ladder encoder for the new HLS packaging service. The API publishes the finished playlist, segments and ZIP under a unique output directory.

### Run the demo

From the repository root in PowerShell, with Docker Desktop running:

```powershell
docker compose -p practice2 -f practice2/architecture/compose.yaml up --build -d --wait
```

Open [http://127.0.0.1:8000/ui/](http://127.0.0.1:8000/ui/) and upload a video.

### Verification

Chrome completed a real VP8 conversion and played and downloaded the result. It also played an HLS ladder, switched from 360p to 1080p and downloaded the four MP4 renditions. The tests verified both silent and audio-containing HLS inputs, and the complete Practice 2 suite passed (64 tests, 84.52% coverage).

The final Docker rebuild was unverified. Encoding time depends on the clip, particularly for AV1 and the four-rendition ladder. H.265 playback depends on browser codec support, and a download is available even when playback is unsupported. The generated HLS files and MP4 bundle remain in the Git-ignored video output directory.

[Demo screenshot](DEMO.png) · [Verification log](log.md)

## Follow-up · Add the previous API exercises

**User**

> Make a start page in the front end to acess all of the previous exercises/endpoints, in addition to the codec converter and encoding ladder ones, divide them into color, images, jpeg and video categories, but keep the endpoints from practice 2 in their own category. Make stages that follow each of the category buttons where you're able to use the endpoints. Try to keep it consistent with the api that we already have,

**Assistant**

The frontend at `/ui/` now opens a start page with Color, Images, JPEG, Video and Practice 2 workspaces. Each previous exercise is selectable from the relevant workspace and can be run with the API's existing parameters and upload fields. Results appear as media previews, JSON reports or downloadable files. The Gemini and Claude metadata implementations are in the Video workspace.

The Practice 2 workbench has moved to `/ui/practice2.html`. It includes the existing codec converter, the adaptive HLS player and an MP4 bundle-only option that calls the original encoding ladder endpoint.

Chrome successfully exercised all 15 previous tools, the codec converter, the original ZIP ladder and the adaptive HLS ladder. The full suite passed (65 tests, 84.52% coverage), including a check that every documented POST route has a corresponding frontend operation. The Docker rebuild remains unverified.

[Start page](HOME.png) · [Video workspace with a metadata result](VIDEO_TOOLS.png)

## Follow-up · Remove AI Check tools from the frontend

**User**

> Remove the AI check endpoints from the front end video workspace section

**Assistant**

Removed Gemini and Claude from the Video workspace and adjusted the home page to list eight video tools. The AI Check endpoints can still be accessed through Swagger. The frontend and AI Check route tests all passed (four tests).

## Follow-up | Monster Video Studio

> Implement the proposed visual and video workflow improvements on a separate branch. Keep the existing folder layout.

**Assistant**

The local branch `feature/monster-video-studio` keeps the [frontend](../architecture/app/frontend/) inside the existing API. The home page includes a playable excerpt, dark and light themes, workspace links and recent results.

In the video workbench, choose a file or use the Big Buck Bunny sample. After a codec conversion, drag **Compare** across the picture to see the source and output together. The dashboard reports actual sizes, bitrate, dimensions, frame rate and encoding time. **Measure VMAF** runs an additional comparison when enabled. FFmpeg builds without libvmaf can still produce the download.

The player supports automatic and manual HLS quality, playback speed, fullscreen, buffer statistics and individual MP4 downloads. FFmpeg reports frame count, speed and estimated time remaining. Cancel requests stop the running encoder.

Browser history keeps up to five source/result pairs when enabled. HLS records refer to server files. Removing a history entry removes the browser copy only. A codec unsupported by the browser may still be downloaded but cannot be compared in that browser.

[Verification results](log.md#monster-video-studio)
