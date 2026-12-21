# Exercise 1 | Big Buck Bunny | 2026-12-21

```http
POST /video/resolution?resolution=640x360
HTTP 200 video/mp4 47157876
```

The resize endpoint returned an MP4. These are the JSON responses from `POST /video/metadata` for the two files.

## Input

`practice2/bbb_mp4/BigBuckBunny_320x180.mp4`

```json
{
  "codec": "h264",
  "profile": "Constrained Baseline",
  "level": 13,
  "width": 320,
  "height": 180,
  "bitrate_bps": 702655,
  "container_bitrate_bps": 867212,
  "fps": 24.0,
  "pix_fmt": "yuv420p",
  "duration_seconds": 596.458333
}
```

## Output

`practice2/video_outputs/BigBuckBunny_640x360_b80e8fb1a3fa40b4a06cdad41c73c5b7.mp4`

```json
{
  "codec": "h264",
  "profile": "High",
  "level": 30,
  "width": 640,
  "height": 360,
  "bitrate_bps": 467487,
  "container_bitrate_bps": 632505,
  "fps": 24.0,
  "pix_fmt": "yuv420p",
  "duration_seconds": 596.458333
}
```


## Practice 2 test suite | 2026-12-21

```powershell
docker compose -f practice2/architecture/compose.yaml run --build --rm --no-deps api python -m pytest -q
```

Pytest output (excerpt, exit code 0):

```text
  /usr/local/lib/python3.12/site-packages/starlette/testclient.py:37: DeprecationWarning: The anyio.abc.BlockingPortal alias is deprecated, use anyio.from_thread.BlockingPortal instead.
Name                                                                Stmts   Miss  Cover   Missing
practice2/architecture/services/videos/video_resolution.py              3      0   100%
TOTAL                                                                 804    138    83%
Required test coverage of 70% reached. Total coverage: 82.84%
102 passed, 1 warning in 8.04s
```
