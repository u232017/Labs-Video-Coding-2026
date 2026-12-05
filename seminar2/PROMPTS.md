# Seminar 2 prompts
## Big Buck Bunny resolution

**My prompt**

> Implement `POST /video/resolution` in `seminar2/s1_refactor/app/main.py`. Use FFmpeg to resize Big Buck Bunny to the requested dimensions and return the converted video. Verify the output resolution and record the prompt here.

**Codex response (summary)**

Added the endpoint with a downloadable MP4 response. Verified with the full Big Buck Bunny clip that a 160 × 90 conversion preserved the AAC audio and duration.

## Testing the endpoint with curl and Swagger

**My prompts**

> Why does the curl request to `POST /video/resolution` fail?

> Why does Swagger return HTTP 422 when I try the endpoint?

**Codex response (summary)**

The API on port 8000 was an older instance and returned HTTP 404. The new instance responded on port 8001 and produced a 160 × 90 MP4. HTTP 422 indicated a validation error. At that stage, the endpoint required an even integer for both width and height.

## Video uploads and saved results

**My prompts**

> Let me upload a video in Swagger, as I do for the image endpoints.

> Let me choose a preset resolution and save each converted video in a folder ignored by Git.

> Check why the updated endpoint is missing or fails when I open Swagger.

> Is it normal for the conversion to take this long?

**Codex response (summary)**

Added optional video uploads with Big Buck Bunny as the default source. Added a resolution dropdown and saved each result under a unique name in `seminar2/video_outputs/`. Verified the saved resolution and the Git ignore rule with an actual upload. At the time, the updated API ran on port 8002. Codex explained that FFmpeg re-encodes the entire clip and Swagger waits for the response.

## Playback and downloads

**My prompts**

> Check why I cannot open the converted MP4 files.

> Run the API so I can watch the converted video in the browser and download it afterward.

> Swagger shows “Failed to fetch”. Run Seminar 2 on port 8000 again.

> What do the video's GET endpoints do? I only see the download.

> Remove the GET endpoints and keep the conversion download.

**Codex response (summary)**

Verified that the saved MP4s contained H.264 video and AAC audio. Added and tested a browser player and a route to serve the MP4, then moved the updated API back to port 8000. Removed both GET routes after the follow-up request and verified that the conversion POST remained available to save and download the MP4.

## Merge resolution and local Swagger

**My prompts**

> Resolve the merge conflicts. Preserve the existing features on my branch and integrate the incoming changes so they work together.

> Start the merged API so I can open it in the browser.

**Codex response (summary)**

Kept the resolution endpoint and its output folder, integrated `POST /video/chroma`, and updated Docker and pytest to use the Seminar 2 package. All 74 tests passed. FFprobe confirmed the resized output and all three chroma modes. Restarted the API on port 8000 and verified that Swagger listed both video endpoints.

## Prompt log

**My prompts**

> Keep a separate prompt log in `seminar2/PROMPTS.md` and add future Seminar 2 prompts there.

> Use the same format as Practice 1, with the prompts and summaries of Codex's replies.

**Codex response (summary)**

Reorganized the history into sections with edited prompts and response summaries.

## Running the current API

**My prompt**

> Start the current Seminar 2 API so I can try it in the browser.

**Codex response (summary)**

Restarted Uvicorn on port 8000 and verified that Swagger listed the resolution, chroma, metadata, tracks, and audio-tracks endpoints.

## Swagger endpoint order

**My prompt**

> In Swagger, show Color first, then Images, JPEG, and Video. Put `POST /video/resolution` first in the Video group.

**Codex response (summary)**

Grouped the endpoints in the requested order, placed Health at the end, and verified the order in the live OpenAPI schema.

**My follow-up prompt**

> Put Health first, before Color.

**Codex response (summary)**

Moved Health to the top of Swagger and kept the remaining groups in order.

**My follow-up prompt**

> Run the API with the updated Swagger order.

**Codex response (summary)**

Confirmed that Swagger was already running on port 8000 and that Health appeared first.

**My follow-up prompt**

> Restart the API with the latest code changes.

**Codex response (summary)**

Combined the duplicate color and video-tracks declarations to preserve both their new exercise labels and existing Swagger groups. Restarted Uvicorn on port 8000 and checked the live schema.

**My follow-up prompt**

> Move the image endpoints from Default to Images and restore the original video exercise titles.

**Codex response (summary)**

Tagged image resize and chroma as Images, restored the original resolution, chroma, and metadata titles, and ordered the Video group by exercise number.
