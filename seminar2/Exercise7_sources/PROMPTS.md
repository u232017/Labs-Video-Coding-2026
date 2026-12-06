# Seminar 2 Exercise 7 prompts and answers

The assistant responses below are summaries.

## 1. Create the endpoint

**User**

> Create an endpoint that outputs a video showing the acroblocks and the motion vectors

**Assistant**

Added `POST /video/motion-vectors` to Seminar 2. FFmpeg draws macroblock outlines and encoder motion vectors over an uploaded H.264 video. The endpoint returns an MP4 and keeps the first audio track if present. Both overlays and invalid-input handling were verified locally.

## 2. Detect camera movement

**User**

> The video produced ignores certain movement in the scene, particularly the one happening when the camera pans or moves forward/backward, can you fix the code so that it is able to detect those types of movement

**Assistant**

Changed the endpoint to estimate motion by comparing consecutive frames. This made camera movement visible even in frames with no stored encoder vectors. Simulated pans, push-ins, and pull-backs retained all 24 frames and showed both overlays.

## 3. Fix the timeout

**User**

> There's an error when attempting to generate the video file now: "
>
> | 504 | ***Undocumented*** |   |
> | --- | ------------------ | - |
>
> Error: Gateway Timeout
>
> ##### Response body
>
> **Download**
> ```json
> {
>   "detail": "Motion vector visualization timed out"
> }
> ```
>
> ##### Response headers
>
> **&#x20;content-length: 50  content-type: application/json  date: Sat,05 Dec 2026 20:16:25 GMT  server: uvicorn&#x20;**
>
> "

**Assistant**

Replaced the slow motion search with a faster one and drew fewer arrows on HD footage. The 30-second 1080p test upload finished in 27 seconds. Long clips could still reach the five-minute limit.

## 4. Use optical flow

**User**

> The program still doesn't draw the proper motion vectors in situations where there's camera movement, camera zoom-ins, zoom-outs and panning don't show any motion vectors despite the changes made to the code. Think on how Optical Flow is calculated between two frames

**Assistant**

Implemented pyramidal Lucas?Kanade optical flow to track features between sampled frames. Yellow arrows showed scene-wide motion, and cyan arrows showed local motion. Tests checked the direction of pans and zooms and verified that stationary footage produced no arrows.

## 5. Restore the missing vectors

**User**

> Now there are quite literally no motion vectors in the resulting video. Fix please

**Assistant**

Replaced subtitle-based arrow drawing with transparent overlays composited directly into the MP4. The estimator compared frames 200 ms apart to make slow motion more visible. The final video was checked for visible arrows in a low-contrast pan, zooms, and real 1080p footage.

## 6. Center the arrows

**User**

> The vectors' behaviour looks good, but they don't match the grid (acroblocks), either adjust the grid or the vectors, but I want the arrows to start at the center of each grid square.

**Assistant**

Made the grid and arrows use the same coordinates. Both arrow colors start at the cell center, and each cell shows at most one arrow. The grid grouped macroblocks on larger videos at this stage.

## 7. Increase grid density

**User**

> Make it so the grid has a lot more squares in it, kind of like the one in the first answer you gave me to this exercise 7. Is it possible to maintain that level of detail in movement estimation and not fet a time-out?

**Assistant**

Restored individual 16?16 grid cells through 1080p and added dense optical flow for local motion. The 1080p grid has 120 columns and 68 rows. A 30-second clip finished in 49 seconds and kept all 900 frames and its audio. Long clips could still time out.
