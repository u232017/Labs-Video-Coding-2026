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

The local branch `feature/monster-video-studio` keeps the [frontend](../architecture/app/frontend/) inside the existing API. The home page includes the 20-second Big Buck Bunny clip, dark and light themes, workspace links and recent results.

In the video workbench, choose a file or use the Big Buck Bunny sample. After a codec conversion, drag **Compare** across the picture to see the source and output together. The dashboard reports actual sizes, bitrate, dimensions, frame rate and encoding time. **Measure VMAF** runs an additional comparison when enabled. FFmpeg builds without libvmaf can still produce the download.

The player supports automatic and manual HLS quality, playback speed, fullscreen, buffer statistics and individual MP4 downloads. FFmpeg reports frame count, speed and estimated time remaining. Cancel requests stop the running encoder.

Browser history keeps up to five source/result pairs when enabled. HLS records refer to server files. Removing a history entry removes the browser copy only. A codec unsupported by the browser may still be downloaded but cannot be compared in that browser.

[Verification results](log.md#monster-video-studio)

## Follow-up | Use the same 20-second video everywhere

> Can you use my 20-second Big Buck Bunny clip in Practice 2, the Video tools and the home page?

**Assistant**

[Home](http://127.0.0.1:8000/ui/) loops the muted clip. [Practice 2](http://127.0.0.1:8000/ui/practice2.html) and [Video](http://127.0.0.1:8000/ui/tools.html?category=video) load the same file automatically without starting a conversion. Choose another file or drag it into the upload area. Switching Video tools preserves the selection. **Use Big Buck Bunny · 20 s** restores the sample.

The API serves the original `practice2/bbb_mp4/BBB_1080p60_20s.mp4` through `GET /video/sample`. It contains 1,200 frames at 1920 × 1080 and 60 fps with AAC audio. A fresh checkout needs a local copy in the mounted BBB directory. Manual uploads still work if the sample is missing.

## Follow-up | Fix the Video status bar

> Why does the status bar stop moving in Video? Can it show the same progress as Practice 2?

**Assistant**

Video used to wait for the full HTTP response. Both workspaces now use [the same progress controller](../architecture/app/frontend/video.js). The bar reserves 5% for upload and 5% for delivery. FFmpeg's processed time drives the middle 90%. The interface shows frame count, encoding speed and estimated seconds remaining when available. It reaches 100% only after the result is ready.

Motion vectors report analysis and rendering separately. The three-track export uses a 20-second target. Metadata, track counting and GOP inspection without re-encoding show a reading indicator because FFprobe does not report a reliable percentage. Cancellable encoding jobs use the same progress ID as Practice 2.

## Follow-up | Share playback and results

> Can you bring the Practice 2 playback controls, speed settings and other video features to Video?

**Assistant**

- Both pages share playback at 0.5×, 1×, 1.5× and 2×, fullscreen and playback statistics.
- Video outputs show source and output sizes, percentage change, dimensions, fps, bitrate and processing time.
- JSON reports keep the source preview. Three audio tracks previews the MP4 inside the ZIP and keeps the archive available for download.
- Recent conversions can reopen the selected tool, its parameters and its result. Browser storage is optional and limited to five entries. Adaptive quality selection remains available for HLS streams.

**Checks**

All eight Video tools completed in Chrome. We verified the 20-second sample on all three pages, 1.5× playback, cancellation during motion analysis, saved-result restoration and HLS switching in Practice 2. A resolution run advanced from 0% through 5%, 18%, 38%, 52%, 66%, 82%, 95% and 99% to 100%. The local suite passed 74 tests with 85.80% coverage. See the [verification log](log.md#shared-video-controls).

## Follow-up | Compare in fullscreen

> Can you limit Compare to resolution and chroma changes, make playback work in fullscreen and remove VMAF from Seminar 2?

**Assistant**

Compare is available after Video resolution and Video chroma subsampling. Drag the divider to adjust the split. Click either side to play or pause, or use the playback bar to seek, mute and expand both videos together. VMAF remains available for Practice 2 codec conversions.

## Follow-up | Compare controls

> Can you replace the words and the question mark in the playback bar with icons?

**Assistant**

I replaced the Play, Mute and fullscreen controls with SVG icons. They change when you pause, mute or leave fullscreen. Each button keeps an accessible name and a tooltip.

## Follow-up | Comparison labels and divider

> I liked the Original and Encoded labels. Can you bring them back and fix the extra arrows at the top of the divider?

**Assistant**

I restored Original on the left and Encoded on the right. Two separate elements were drawing arrows. I removed the duplicate and centered a single double-headed arrow inside the white circle. You can drag the circle while the videos play.

## Follow-up | Show readable results and keep JSON downloads

> Can the result look like the metrics panel in my screenshot? I still want Download to give me the JSON file.

**Assistant**

The result panel now shows labels, values and units. Download keeps the original JSON response, including details omitted from the preview.

- **Color conversion** shows the Y, U and V components.
- **Mini-JPEG** shows estimated size and PSNR.
- **JPEG vs JPEG 2000** groups size, target compliance, PSNR and SSIM by codec.
- **Video metadata** shows codec, profile, resolution, frame rate, duration, bitrates, pixel format and level.
- **MP4 tracks** lists the track count, type and codec of each track.
- **GOP inspection** summarizes frame counts by type. The download includes the full sequence and individual frame sizes.

## Follow-up | Place each report below the video

> Can you move the information below the player and only show the full video metadata in Video metadata?

**Assistant**

I moved the report below the player and its controls. The subtitle identifies the selected tool. MP4 tracks and GOP inspection each show their own results. Video conversions show file sizes, size change and processing time when available. Resizing also shows the output resolution and bitrate.

**Checks**

In Chrome, the 20-second BBB clip produced two tracks and 1,200 frames. The GOP report counted 7 I-frames, 351 P-frames and 842 B-frames. I checked the position of all three video reports and verified that their downloads matched the API responses.

## Follow-up | Unsupported image dimensions

> Why did the request fail with "Unsupported image dimensions"?

**Assistant**

The [API](../architecture/app/main.py) checks the number of pixels before processing an image. Mini-JPEG and codec comparison accept up to 4 million pixels. Image resizing and chroma subsampling accept up to 20 million. Resizing also requires both dimensions to be at least as large as the reduction factor. The screenshot alone did not identify which check failed.

## Follow-up | Running the web app locally

> How can the website work if I haven't started the APIs myself?

**Assistant**

The FastAPI server was still running in the background. It serves the [frontend](http://127.0.0.1:8000/ui/) and the exercise endpoints on the same port. The [health endpoint](http://127.0.0.1:8000/health) returned HTTP 200 when checked. The backend can run FFmpeg locally when no separate worker is configured. You can inspect the routes in the [API documentation](http://127.0.0.1:8000/docs).

## Follow-up | Author credits and UPF logo

> Can you add our names and the Universitat Pompeu Fabra logo at the bottom of the website?

**Assistant**

I added a shared footer with Blanca & Carles, Video Coding 2026 and a [UPF logo](https://commons.wikimedia.org/wiki/File:Logo_UPF.jpg) linking to the university. The home page keeps the Big Buck Bunny attribution and licence link. I checked the home page, Practice 2 and Video at a mobile width of 375 pixels.

## Follow-up | Transparent logo background

> Can you remove the white rectangle around the UPF logo?

**Assistant**

I removed the white background from the footer link and applied a [CSS filter](../architecture/app/frontend/styles.css) to make the background of the local JPEG transparent on screen. The logo appears red in light mode and white in dark mode. I checked both versions in Chrome.

## Follow-up | AV1 Speedrun

> Can you add the fast AV1 competition settings to the web app and keep regular AV1 available?

**Assistant**

Practice 2 now offers AV1 Speedrun alongside AV1. The speedrun uses SVT-AV1 preset 11, CRF 38 and fast-decode=1, with automatic threading and video-only MP4 output. Regular AV1 still uses libaom and WebM with Opus. Selecting Speedrun checks Measure VMAF by default. You can clear it to skip quality analysis. Encode time excludes that analysis.

The browser test with BBB recorded 6.419 seconds of encoding and 91.72 VMAF. This is one local run. CPU load and power settings can change timing. The server requires FFmpeg with libsvtav1 for this option.

## Follow-up | Add color effects

> Add the original, sepia, black-and-white and negative effects to image and video processing, and expose video effects in the Practice 2 workbench.

**Assistant**

Added `/image/color-effects` for PNG or JPEG uploads and `/video/color-effects` for full-video processing. The Practice 2 workbench applies the selected effect while using the selected codec/container; the Video resolution tool can combine an effect with its requested dimensions. Unsupported effect values return HTTP 422. Swagger and the root README include image and video examples.

The focused checks and FFprobe measurements are recorded in the [color effects verification log](log.md#color-effects).

## Follow-up | Make color effects a separate processing mode

> lo de lo videos queria era que lo puesieras como un nuevo processing mode no integrado en el cambio de codec

**Assistant**

Added **Color effects** as its own Practice 2 processing mode, separate from **Codec converter** and **Encoding ladder**. Its own controls select the effect and output codec, and saved results restore that mode and its settings. The codec converter no longer shows color-effect controls or calls the effects endpoint.

## Follow-up | Keep the three modes in one row and remove the effect codec option

> quiero ue se vean las 3 en la misma fila y en color efect no tiene que haber una opcion del codec

**Assistant**

The three processing modes now share one row. **Color effects** only asks for the effect and processes the uploaded video, keeping its container and video codec where supported. It does not expose a codec choice. History restores the selected effect.
