# Practice 2 · Exercise 7 · Verification Log

## Checks

- Focused API tests passed: 6 passed (all four effects, omitted effect default, and invalid effect).
- FFprobe command used by the API test:

  ```sh
  ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height -of json output.mp4
  ```

  Observed for each effect at `resolution=160x90`: `codec_name=h264`, `width=160`, `height=90`; HTTP content type was `video/mp4`. FFmpeg also decoded one output frame without errors. The test verifies the selected filter in the executed FFmpeg command.
- Full Practice 2 suite: 79 passed, 2 failed. The two failures are the existing adaptive HLS tests; both variant playlist requests return 404 because the stream-serving route rejects nested asset paths. Running those tests alone reproduces the same failures. No HLS code was changed.
- Practice 2 frontend syntax check: passed with `node --check`.
- Python syntax check: passed with `python -m py_compile`.

## Limitations

The host environment does not have pytest or FFmpeg installed; API and media checks ran in the existing Practice 2 Docker image. The output check decodes one frame from each result rather than playing the full clip.
