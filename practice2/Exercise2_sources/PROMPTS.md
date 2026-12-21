# Practice 2 · Exercise 2 · Codec Convert

## My prompt

> Create a folder for Exercise 2 with its own PROMPTS.md. Add an endpoint that accepts a video and lets us choose VP8, VP9, H.265 or AV1 interactively.

## Agent response

We added `POST /video/codec-convert` to the [FastAPI app](../architecture/app/main.py). In [Swagger UI](http://127.0.0.1:8000/docs), open **Video → POST /video/codec-convert → Try it out**. Choose a codec, upload a file in the `video` field, click **Execute** and download the result.

The [conversion service](../architecture/services/videos/video_codec_convert.py) uses the first video stream and includes the first audio track when present. We chose the following container and audio combinations for compatibility.

| Swagger option | FFmpeg encoder | Download | Audio |
| --- | --- | --- | --- |
| VP8 | libvpx | WebM | Opus |
| VP9 | libvpx-vp9 | WebM | Opus |
| H.265 | libx265 | MP4 | AAC |
| AV1 | libaom-av1 | WebM | Opus |

The endpoint accepts common video containers including MP4, MOV, WebM, MKV and AVI. The upload limit is 256 MiB and FFmpeg has 300 seconds to finish. Use a short clip for the first AV1 test. See the [verification log](log.md).

## Follow-up

> Call it Codec Convert.

Updated the Swagger title to **Practice 2 · Exercise 2 · Codec Convert** and initially kept the route unchanged.

## Follow-up | Rename the route and service

> Rename the endpoint itself to codec-convert.

> Change the filename too.

We changed the route to `POST /video/codec-convert`, renamed the service to [video_codec_convert.py](../architecture/services/videos/video_codec_convert.py) and updated the imports, tests and documentation. All 107 tests passed at this stage.

## Follow-up | Open Swagger

> Open it in Swagger for me.

We checked the operation ID in the running API and opened [Codec Convert](http://127.0.0.1:8000/docs#/Video/video_convert_video_codec_convert_post) directly in the browser.

## Follow-up | Group endpoint tests

> Put all the endpoint tests together.

We moved the motion-vector HTTP tests into [test_api.py](../architecture/tests/test_api.py), grouped the tests by Swagger section and added a GOP inspection test. The optical-flow algorithm tests stayed separate. All 108 tests passed with 84.33% coverage.

## Follow-up | Remove legacy tests

> Remove test_s1.py and explain why cv2 appears in the API tests.

Removed 52 unit cases for color conversion, image resizing and compression. The endpoint tests remain in test_api.py. OpenCV was already a dependency. The motion-vector tests use it to generate zoom and pan sequences. Docker reported 56 passed, one warning and 82.57% coverage.


## Follow-up | Install OpenCV locally

> The cv2 import fails. How do I install it? Add all the required dependencies to the requirements files.

OpenCV was already listed in [requirements.txt](../architecture/requirements.txt), but it was missing from our local Python 3.13 environment. We installed it, listed Pydantic and Starlette explicitly and made [requirements-test.txt](../architecture/requirements-test.txt) include the runtime packages. We verified that the API imported successfully and all 56 tests passed locally.

```powershell
python -m pip install -r practice2/architecture/requirements-test.txt
```

## Follow-up | Remove conftest.py

**My prompt**
> What does conftest.py do?

It provided the same textured test frame to the API and optical-flow tests through a shared pytest fixture.

> Remove conftest.py.

Moved the shared test frame generator into test_optical_flow.py and imported it explicitly in test_api.py. All 56 local tests passed in 31.42 seconds.


## Follow-up | Check container and audio compatibility

**My prompt**

> Did we use compatible containers and audio codecs, and does FFmpeg include an AV1 encoder?

We sent a one-second H.264/AAC clip to the live endpoint for all four options. FFprobe and the file headers confirmed WebM with Opus for VP8, VP9 and AV1, and MP4 with AAC for H.265. The local FFmpeg encoder list also included libaom-av1.


## Follow-up | Show the converted video properties

**My prompt**

> I watched the converted video and it looks good, but I can't see its properties when I open the downloaded file. Can you make sure the file itself contains the video codec, bitrate, resolution, frame rate, duration and audio codec in its metadata so I can check them in my media player without opening Swagger?

**My follow-up prompts**

> Go ahead and change the code.

> Keep the properties visible.

**Agent response**

We added a summary to the downloaded file's `Comment` tag. It lists the video codec, resolution, frame rate, average video bitrate, duration and audio codec. When WebM lacks a video bitrate field, we calculate the average from the encoded video packet sizes and duration. We also write it to the video track's `BPS` tag.

We used FFprobe to verify all four formats with and without audio. The [verification log](log.md) includes the comments read from the files. Some players and Windows Explorer may omit WebM tags from their properties panels. Previously downloaded files need to be converted again to include the new tags.

After rebuilding the API in Docker, all 56 tests passed with 83.06% coverage and one Starlette deprecation warning.
