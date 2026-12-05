# Seminar 2 prompts

## Big Buck Bunny resolution

1. Create a prompt for an endpoint that changes the resolution of Big Buck Bunny using FFmpeg in the backend. The response format is flexible. Deliver the endpoint and record the prompt in `PROMPTS.md`.
2. Use a route such as `POST /video/resolution`.
3. Implement the endpoint in `seminar2/s1_refactor/app/main.py`.

## Uploads and saving results

4. Diagnose the error when calling the endpoint with curl.
5. Explain the HTTP 422 shown in Swagger.
6. Allow users to upload a video the same way they upload images.
7. Let users choose the resolution and save converted videos in a folder ignored by Git.
8. Check why the endpoint is not working.
9. Explain why conversion takes a while.

## Playback and downloads

10. Check why the converted files cannot be opened.
11. Investigate the error when trying to view the saved video.
12. Run the application so the video can be watched in the browser and downloaded afterward.

## Prompt log

13. Record all Seminar 2 prompts in a new `PROMPTS.md` inside the `seminar2` folder, and keep adding future prompts there.
14. Diagnose the Swagger “Failed to fetch” error and run the Seminar 2 API on port 8000 again.
15. Explain what the video GET endpoints are used for.
16. Explain why the video is offered as a download instead of playing in Swagger.
17. Remove the video GET endpoints and keep the conversion download.
18. Resolve the merge conflicts, preserve my branch's existing behavior, and integrate the incoming changes so both features work together.
19. Run the merged Seminar 2 API so I can open it in the browser.

## Consolidated implementation prompt

> Add `POST /video/resolution` in `seminar2/s1_refactor/app/main.py`. Accept a video upload, offer a list of output resolutions, and use Big Buck Bunny if no file is supplied. Convert the video to MP4 with FFmpeg and verify the output resolution. Save each result in a Git-ignored folder and make it playable and downloadable in the browser.
