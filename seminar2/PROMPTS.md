# Seminar 2 prompts

## Exercise prompts

- [Exercise 1 ? AI guides with and without repository context](Exercise1_sources/PROMPTS.md)
- [Exercise 2 ? Video resolution](Exercise2_sources/PROMPTS.md)
- [Exercise 3 ? Video chroma subsampling](Exercise3_sources/PROMPTS.md)
- [Exercise 4 ? Video metadata](Exercise4_sources/PROMPTS.md)
- [Exercise 5 ? Audio track packaging](Exercise5_sources/PROMPTS.md)
- [Exercise 6 ? MP4 track inspection](Exercise6_sources/PROMPTS.md)
- [Exercise 8 ? YUV histogram](Exercise8_sources/PROMPTS.md)
- [Exercise 9 · GOP explorer](exercise9_sources/PROMPTS.md)
- [Exercise 10 · Video metadata implementation comparison](Exercise10_sources/PROMPTS.md)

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

## Prompt files by exercise

**My prompt**

> Put each Seminar 2 exercise's prompts in the `PROMPTS.md` file in its own exercise folder.

**Codex response (summary)**

Moved the resolution history to Exercise 2, documented the guide requests for Exercise 1 from the comparison, and linked the existing Exercise 3?6 logs. The main log records the shared API work.

## Video service organization

**My prompt**

> Give each video operation its own service module, following the structure used for the image services.

**Codex response (summary)**

Separated resolution, chroma, metadata, audio packaging, track inspection, and the YUV histogram into their own modules. Moved the resolution FFmpeg command out of the API handler and verified all six endpoints with a generated video fixture. The suite passed 80 tests with 80.49% coverage.

**My follow-up prompt**

> Give the image service modules an `image_` prefix to match the video service naming.

**Codex response (summary)**

Renamed the image modules to `image_resize.py`, `image_chroma.py`, and `image_codec_comparison.py` and updated the application and test imports.
