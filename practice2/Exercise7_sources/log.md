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

## Independent review

The results above are the implementation agent's earlier observations. Codex reran the suite from a clean Git archive of PR #59 at 8c993dd after main was incorporated. The earlier HLS failures did not recur.

`python -m pytest practice2/architecture/tests -q --tb=short`

Observed 82 passed in 66.29 seconds with 85.79% coverage. The configured minimum is 70%.

### Additional media check

Run the PR server locally on port 8000. These PowerShell commands reproduce the local Python HTTP and FFmpeg check in a fresh directory.

```powershell
$dir = New-Item -ItemType Directory -Path (Join-Path $env:TEMP ([guid]::NewGuid().ToString()))
Push-Location $dir.FullName
ffmpeg -v error -f lavfi -i color=red:s=320x180:r=3:d=1 -c:v libvpx-vp9 red.webm
$fields = 'stream=codec_name,width,height,nb_read_frames:format=format_name'
ffprobe -v error -count_frames -show_entries $fields -of csv red.webm
foreach ($effect in 'original','negative','sepia','black-and-white') {
    $url = "http://127.0.0.1:8000/video/resolution?effect=$effect&codec=VP9&format=webm"
    curl.exe -fsS -F 'video=@red.webm' -o "$effect.mp4" -w "%{http_code} %{content_type}" $url
    ffprobe -v error -count_frames -show_entries $fields -of csv "$effect.mp4"
    ffmpeg -v error -i "$effect.mp4" -vf scale=1:1 -pix_fmt rgb24 -f rawvideo "$effect.rgb"
    Format-Hex -Path "$effect.rgb"
}
Pop-Location
```

The input probe confirmed VP9/WebM, 320 by 180, three frames. The check required all three frames to decode with the expected color, VP9/WebM output and unchanged dimensions when only applying an effect. The API does not expose codec or format parameters on this route. The extra query parameters test what happens when a caller attempts to select them.

| Effect | RGB measured on each of the three frames | Color check |
| --- | --- | --- |
| Original | 255, 0, 0 | Red preserved |
| Negative | 1, 255, 255 | Cyan |
| Sepia | 99, 87, 68 | Warm brown |
| Black and white | 77, 75, 78 | Channels within 3 levels |

All responses were HTTP 200, video/mp4. FFprobe reported H.264, 640 by 360 and three frames for every output. Frame count and appearance passed. Codec, container and independent sizing failed.
