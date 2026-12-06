# Seminar 2 Exercise 8 prompts and answers

## YUV histogram video

**My prompt**

> Add `POST /video/yuv-histogram` to the Seminar 2 FastAPI app. Accept a video upload and use FFmpeg's `histogram` filter to show the Y, U, and V distributions side by side for each frame. Return the result as a downloadable MP4. Test it with Big Buck Bunny and save a PNG capture from the generated video in `Exercise8_sources/`.

**Codex response (summary)**

Added the endpoint under **Video** in Swagger. The FFmpeg filter displays one histogram per component in Y, U, V order. The MP4 contains the histogram animation without audio. [FFmpeg histogram documentation](https://ffmpeg.org/ffmpeg-filters.html#histogram)

Uploaded a five-second Big Buck Bunny excerpt through the running API. FFprobe verified that the response was a 768 × 212 H.264 video lasting five seconds. The capture below is a frame from two seconds into that response.

![Y, U, and V histograms from left to right](yuv_histogram.png)

**My follow-up prompt**

> Should `services/video.py` import the existing image services and apply them to video?

**Codex response (summary)**

The API imports the image and video services and calls the one that matches the request. The image functions process individual images. FFmpeg already applies the histogram filter to every frame in the video stream, so the histogram service can process the whole video directly. A shared helper is appropriate when both services need the same logic with the same inputs.
