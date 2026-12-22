import json
from io import BytesIO
from random import Random
import re
import subprocess
from threading import BoundedSemaphore
from unittest.mock import patch
from uuid import uuid4
from zipfile import ZipFile

import cv2
import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from practice2.architecture.app import main
from practice2.architecture.app.main import app
from practice2.architecture.services.videos import video_metadata_ai
from practice2.architecture.tests.test_optical_flow import make_textured_frame


# Shared API fixtures

@pytest.fixture
def client(monkeypatch):
    monkeypatch.delenv("FFMPEG_URL", raising=False)
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def image_upload():
    source = BytesIO()
    pixels = Image.frombytes("RGB", (32, 24), Random(42).randbytes(32 * 24 * 3))
    pixels.save(source, format="PNG")
    return {"image": ("source.png", source.getvalue(), "image/png")}


@pytest.fixture(scope="module")
def video_upload(tmp_path_factory):
    clip = tmp_path_factory.mktemp("video") / "clip.mp4"
    subprocess.run(
        [
            "ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=128x72:r=5:d=21",
            "-f", "lavfi", "-i", "sine=d=21", "-c:v", "libx264", "-c:a", "aac",
            str(clip),
        ],
        check=True, capture_output=True, timeout=30,
    )
    return {"video": ("clip.mp4", clip.read_bytes(), "video/mp4")}


# Health and documentation

def test_home_redirects_to_docs(client):
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/docs"


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.parametrize("route", ["/docs", "/redoc", "/docs/oauth2-redirect"])
def test_documentation_pages(client, route):
    response = client.get(route)
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")


def test_frontend_is_served_with_its_assets(client):
    page = client.get("/ui/")
    assert page.status_code == 200 and "Choose a workspace" in page.text
    for category in ("color", "images", "jpeg", "video"):
        assert f"tools.html?category={category}" in page.text
    assert "practice2.html" in page.text
    workbench = client.get("/ui/practice2.html")
    assert workbench.status_code == 200 and "Video workbench" in workbench.text
    assert 'value="effects"> Color effects' in workbench.text
    assert 'id="effect-controls" hidden' in workbench.text
    assert 'id="color-effect"' in workbench.text
    assert "effect-codec" not in workbench.text
    assert "grid-template-columns: repeat(3, minmax(0, 1fr))" in client.get("/ui/styles.css").text
    for effect in ("original", "sepia", "black-and-white", "negative"):
        assert f'value="{effect}"' in workbench.text
    assert client.get("/ui/tools.html?category=video").status_code == 200
    for asset in ("styles.css", "common.js", "app.js", "tools.js", "studio.js", "video.js", "history.js", "monster.svg", "vendor/hls.min.js"):
        assert client.get("/ui/" + asset).status_code == 200


def test_frontend_covers_the_api_post_routes(client):
    schema = client.get("/openapi.json").json()["paths"]
    previous_tools = client.get("/ui/tools.js").text
    workbench = client.get("/ui/app.js").text
    history = client.get("/ui/history.js").text
    paths = {
        path for path, methods in schema.items()
        if "post" in methods and "AI Check" not in methods["post"].get("tags", [])
    }
    previous_paths = set(re.findall(r'path: "(/[^"]+)"', previous_tools))
    practice_paths = {"/video/codec-convert", "/video/color-effects", "/video/encoding-ladder", "/video/encoding-ladder/stream"}
    assert previous_paths == paths - practice_paths
    for path in practice_paths:
        assert path in workbench
    assert '/video/color-effects?effect=' in workbench
    effect_parameters = schema["/video/color-effects"]["post"]["parameters"]
    assert "effect" in {parameter["name"] for parameter in effect_parameters}
    assert "codec" not in {parameter["name"] for parameter in effect_parameters}
    assert 'record.mode === "effects"' in history


def test_shared_sample(client, tmp_path, video_upload, monkeypatch):
    monkeypatch.setenv("BIG_BUCK_BUNNY_PATH", str(tmp_path / "default.mp4"))
    assert client.get("/video/sample").status_code == 404
    sample = tmp_path / "BBB_1080p60_20s.mp4"
    sample.write_bytes(video_upload["video"][1])
    response = client.get("/video/sample")
    assert response.content == sample.read_bytes()
    assert response.headers["content-type"] == "video/mp4"
    assert 'src="/video/sample"' in client.get("/ui/").text


@pytest.mark.parametrize("route", [
    "resolution?resolution=320x180", "chroma?sampling=4:2:0", "yuv-histogram",
    "motion-vectors", "audio-tracks", "gop?g=24",
])
def test_tracked_video_tools(client, video_upload, tmp_path, monkeypatch, route):
    monkeypatch.setenv("VIDEO_OUTPUT_DIR", str(tmp_path))
    job = uuid4()
    headers = {"X-Progress-Id": str(job)}
    if route.startswith("resolution"):
        headers["X-Measure-VMAF"] = "true"
    result = client.post("/video/" + route, files=video_upload, headers=headers)
    assert result.status_code == 200
    assert client.get(f"/video/progress/{job}").status_code == 404
    if not route.startswith("gop"):
        metrics = json.loads(result.headers["X-Video-Metrics"])
        assert metrics["width"] > 0 and metrics["seconds"] > 0
        if route.startswith("resolution"):
            assert "vmaf" in metrics


@pytest.mark.parametrize("effect", ["original", "sepia", "black-and-white", "negative"])
def test_video_color_effects_keep_input_codec_and_container(client, tmp_path, effect):
    source = tmp_path / "source.mp4"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=c=red:s=64x48:r=2:d=1",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", str(source)],
        check=True, timeout=30,
    )
    response = client.post(
        "/video/color-effects", params={"effect": effect},
        files={"video": (source.name, source.read_bytes(), "video/mp4")},
    )
    assert response.status_code == 200, response.text
    assert response.headers["content-type"] == "video/mp4"
    output = tmp_path / f"{effect}.mp4"
    output.write_bytes(response.content)
    metadata = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-of", "json", str(output),
    ]))["streams"][0]
    assert metadata["codec_name"] == "h264"
    assert (metadata["width"], metadata["height"]) == (64, 48)
    frames = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(output),
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ])
    means = np.frombuffer(frames, dtype=np.uint8).reshape(-1, 48, 64, 3).mean(axis=(1, 2))
    assert len(means) == 2
    for red, green, blue in means:
        if effect == "black-and-white":
            assert max(red, green, blue) - min(red, green, blue) < 5
        elif effect == "negative":
            assert red < 50 and green > 180 and blue > 180
        elif effect == "sepia":
            assert red > green > blue
        elif effect == "original":
            assert red > green * 2 and red > blue * 2


def test_video_color_effects_keep_webm_vp8_input(client, tmp_path):
    source = tmp_path / "source.webm"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=c=red:s=64x48:r=2:d=1",
         "-c:v", "libvpx", "-deadline", "good", "-cpu-used", "5", "-b:v", "2M",
         "-pix_fmt", "yuv420p", str(source)],
        check=True, timeout=30,
    )
    response = client.post(
        "/video/color-effects", params={"effect": "sepia"},
        files={"video": (source.name, source.read_bytes(), "video/webm")},
    )
    assert response.status_code == 200, response.text
    assert response.headers["content-type"] == "video/webm"
    output = tmp_path / "effect.webm"
    output.write_bytes(response.content)
    metadata = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-of", "json", str(output),
    ]))["streams"][0]
    assert metadata["codec_name"] == "vp8"


def test_video_resolution_can_apply_effect_without_changing_requested_size(client, video_upload, tmp_path):
    response = client.post(
        "/video/resolution", params={"resolution": "160x90", "effect": "negative"}, files=video_upload,
    )
    assert response.status_code == 200
    output = tmp_path / "resized.mp4"
    output.write_bytes(response.content)
    dimensions = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(output)],
    )
    assert dimensions.decode().strip() == "160,90"


def test_color_effects_reject_unsupported_values(client, image_upload, video_upload):
    assert client.post("/image/color-effects", params={"effect": "wat"}, files=image_upload).status_code == 422
    assert client.post("/video/color-effects", params={"effect": "wat"}, files=video_upload).status_code == 422


def test_video_progress_reports_ffmpeg_time(client, video_upload, tmp_path):
    source = tmp_path / "input.mp4"
    source.write_bytes(video_upload["video"][1])
    progress_id = uuid4()
    url = f"/video/progress/{progress_id}"
    with main.report_video_progress(progress_id, source) as report:
        assert client.get(url).json() == {"percent": None, "finalizing": False}
        report.write_text("out_time_us=10500000\nprogress=continue\n", encoding="ascii")
        assert client.get(url).json() == {"percent": 50, "finalizing": False}
        report.write_text("out_time_us=21000000\nprogress=end\n", encoding="ascii")
        assert client.get(url).json() == {"percent": 100, "finalizing": True}
    assert client.get(url).status_code == 404


@pytest.mark.parametrize("with_audio", [False, True])
def test_stream_ladder_serves_hls_and_mp4_bundle(client, tmp_path, monkeypatch, with_audio):
    monkeypatch.setenv("VIDEO_OUTPUT_DIR", str(tmp_path / "outputs"))
    source = tmp_path / "clip.mp4"
    command = ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=128x72:r=5:d=2"]
    if with_audio:
        command.extend(["-f", "lavfi", "-i", "sine=d=2", "-c:a", "aac"])
    subprocess.run([*command, "-c:v", "libx264", str(source)], check=True, timeout=30)
    response = client.post(
        "/video/encoding-ladder/stream", files={"video": (source.name, source.read_bytes())},
        headers={"X-Progress-Id": str(uuid4())},
    )
    assert response.status_code == 200, response.text
    urls = response.json()
    playlist = client.get(urls["playlist_url"])
    assert playlist.status_code == 200
    assert playlist.headers["content-type"] == "application/vnd.apple.mpegurl"
    base = urls["playlist_url"].rsplit("/", 1)[0]
    for rendition in ("360p", "480p", "720p", "1080p"):
        assert f"{rendition}/index.m3u8" in playlist.text
        media = client.get(f"{base}/{rendition}/index.m3u8")
        assert media.status_code == 200 and "#EXT-X-ENDLIST" in media.text
        segment = next(line for line in media.text.splitlines() if line.endswith(".ts"))
        result = client.get(f"{base}/{rendition}/{segment}")
        assert result.status_code == 200 and result.content[0] == 0x47
    download = client.get(urls["download_url"])
    assert download.status_code == 200
    with ZipFile(BytesIO(download.content)) as bundle:
        assert set(bundle.namelist()) == {"360p.mp4", "480p.mp4", "720p.mp4", "1080p.mp4"}
        assert client.get(f"{base}/720p.mp4").content == bundle.read("720p.mp4")
    assert client.get(f"{base}/missing.ts").status_code == 404


def test_studio_metrics(client, video_upload):
    response = client.post("/video/codec-convert?codec=VP8", files=video_upload,
                           headers={"X-Progress-Id": str(uuid4()), "X-Measure-VMAF": "true"})
    assert response.status_code == 200
    metrics = json.loads(response.headers["X-Video-Metrics"])
    assert metrics["width"] == 128 and metrics["height"] == 72
    assert metrics["bitrate"] > 0 and metrics["seconds"] > 0
    assert metrics["vmaf"] is None or 0 <= metrics["vmaf"] <= 100


def test_studio_cancellation(client, video_upload, tmp_path):
    source = tmp_path / "input.mp4"
    source.write_bytes(video_upload["video"][1])
    progress_id = uuid4()
    url = f"/video/progress/{progress_id}"
    with pytest.raises(main.HTTPException) as error:
        with main.report_video_progress(progress_id, source) as job:
            job.write_text("frame=50\nout_time_us=10000000\nspeed=2x\nprogress=continue\n")
            data = client.get(url).json()
            assert data["frame"] == 50 and data["speed"] == 2 and data["eta"] == 6
            assert client.delete(url).status_code == 200
            assert job.cancel.is_set()
    assert error.value.status_code == 409
    assert client.delete(url).status_code == 404


# Color

def test_rgb_to_yuv(client):
    response = client.post("/color/rgb-to-yuv", json={"r": 255, "g": 0, "b": 0})
    assert response.status_code == 200
    assert response.json() == pytest.approx({"y": 76.245, "u": -37.51815, "v": 156.825})


# Images

@pytest.mark.parametrize("effect", ["original", "sepia", "black-and-white", "negative"])
def test_image_color_effects_preserve_dimensions(client, effect):
    source = BytesIO()
    Image.new("RGB", (32, 24), (210, 45, 20)).save(source, format="PNG")
    response = client.post(
        "/image/color-effects", params={"effect": effect},
        files={"image": ("source.png", source.getvalue(), "image/png")},
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"
    with Image.open(BytesIO(response.content)) as result:
        assert result.format == "PNG"
        assert result.size == (32, 24)
        red, green, blue = result.getpixel((16, 12))
        if effect == "original":
            assert (red, green, blue) == (210, 45, 20)
        elif effect == "black-and-white":
            assert abs(red - green) < 3 and abs(green - blue) < 3
        elif effect == "negative":
            assert red < 60 and green > 180 and blue > 210
        elif effect == "sepia":
            assert red > green > blue


@pytest.mark.parametrize("route", ["/image/resize", "/images/resize"])
def test_resize_returns_jpeg_from_ffmpeg(client, image_upload, route):
    response = client.post(
        route, params={"factor": 2, "algorithm": "lanczos"}, files=image_upload,
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/jpeg"
    with Image.open(BytesIO(response.content)) as image:
        assert image.format == "JPEG"
        assert image.size == (16, 12)


@pytest.mark.parametrize(("sampling", "ratio"), [
    ("4:4:4", (1, 1)),
    ("4:2:2", (2, 1)),
    ("4:2:0", (2, 2)),
])
def test_chroma_returns_requested_sampling(client, image_upload, sampling, ratio):
    response = client.post("/image/chroma", params={"sampling": sampling}, files=image_upload)
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/jpeg"
    with Image.open(BytesIO(response.content)) as image:
        assert image.format == "JPEG"
        assert image.size == (32, 24)
        luma, *chroma = image.layer
        for component in chroma:
            assert luma[1] == ratio[0] * component[1]
            assert luma[2] == ratio[1] * component[2]


def test_openapi_lists_codec_comparison(client):
    response = client.get("/openapi.json")
    assert response.status_code == 200
    assert "post" in response.json()["paths"]["/image/compare-codecs"]


@pytest.mark.parametrize(("target", "target_met"), [(4000, True), (1, False)])
def test_compare_codecs_returns_quality_and_actual_sizes(client, image_upload, target, target_met):
    response = client.post(
        "/image/compare-codecs", params={"target_size_bytes": target}, files=image_upload,
    )
    assert response.status_code == 200
    result = response.json()
    assert result["target_size_bytes"] == target
    for codec in ("jpeg", "jpeg2000"):
        metrics = result[codec]
        assert metrics["size_bytes"] > 0
        assert (metrics["size_bytes"] <= target) is target_met
        assert metrics["target_met"] is target_met
        assert metrics["psnr_db"] is None or metrics["psnr_db"] > 0
        assert -1 <= metrics["ssim"] <= 1


# JPEG

def test_mini_jpeg_returns_size_and_psnr(client, image_upload):
    response = client.post("/jpeg/encode", params={"quality": 50}, files=image_upload)
    assert response.status_code == 200
    result = response.json()
    assert result["size_bytes"] > 0
    assert result["psnr_db"] > 0


def test_invalid_image_is_rejected(client):
    response = client.post("/jpeg/encode", files={"image": ("bad.png", b"invalid")})
    assert response.status_code == 422
    assert response.json()["detail"] == "Expected a readable PNG or JPEG"


# Shared image and JPEG validation

def test_image_file_size_limit(client, image_upload, monkeypatch):
    size = len(image_upload["image"][1])
    monkeypatch.setattr(main, "MAX_IMAGE_UPLOAD_BYTES", size)
    assert client.post("/jpeg/encode", files=image_upload).status_code == 200

    monkeypatch.setattr(main, "MAX_IMAGE_UPLOAD_BYTES", size - 1)
    response = client.post("/jpeg/encode", files=image_upload)
    assert response.status_code == 413
    assert client.get("/health").json() == {"status": "ok"}


def test_image_processing_capacity(client, image_upload, monkeypatch):
    slots = BoundedSemaphore(1)
    monkeypatch.setattr(main, "image_processing_slots", slots)

    with slots:
        response = client.post("/jpeg/encode", files=image_upload)
        assert response.status_code == 503
        assert response.headers["Retry-After"] == "1"
        assert client.get("/health").json() == {"status": "ok"}

    assert client.post("/jpeg/encode", files=image_upload).status_code == 200


@pytest.mark.parametrize(("route", "params"), [
    ("/image/resize", {"factor": 3}),
    ("/image/chroma", {"sampling": "4:1:1"}),
    ("/jpeg/encode", {"quality": 0}),
    ("/image/compare-codecs", {"target_size_bytes": 0}),
])
def test_image_endpoints_reject_invalid_parameters(client, image_upload, route, params):
    assert client.post(route, params=params, files=image_upload).status_code == 422


# Video

@pytest.mark.parametrize(("route", "params", "media_type"), [
    ("resolution", {"resolution": "160x90"}, "video/mp4"),
    ("chroma", {"sampling": "4:4:4"}, "video/mp4"),
    ("metadata", {}, "application/json"),
    ("tracks", {}, "application/json"),
    ("audio-tracks", {}, "application/zip"),
    ("yuv-histogram", {}, "video/mp4"),
])
def test_video_routes_use_services(client, video_upload, tmp_path, monkeypatch, route, params, media_type):
    monkeypatch.setenv("VIDEO_OUTPUT_DIR", str(tmp_path))
    response = client.post(f"/video/{route}", params=params, files=video_upload)
    assert response.status_code == 200
    assert response.headers["content-type"] == media_type


def test_resolution_bitrate(client, video_upload, tmp_path, monkeypatch):
    monkeypatch.setenv("VIDEO_OUTPUT_DIR", str(tmp_path))
    params = {"resolution": "320x180", "bitrate": 450}
    with patch.object(subprocess, "run", wraps=subprocess.run) as run:
        result = client.post("/video/resolution", params=params, files=video_upload)
    assert result.status_code == 200
    command = run.call_args.args[0]
    assert command[command.index("-b:v") + 1] == "450k"
    assert command[command.index("-vf") + 1].startswith("scale=320:180")
    for invalid in (0, 100001):
        params["bitrate"] = invalid
        assert client.post("/video/resolution", params=params, files=video_upload).status_code == 422


def test_encoding_ladder(client, tmp_path):
    source = tmp_path / "portrait.mp4"
    subprocess.run([
        "ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=90x160:r=5:d=1",
        "-c:v", "libx264", str(source),
    ], check=True)
    with patch.object(subprocess, "run", wraps=subprocess.run) as run:
        response = client.post("/video/encoding-ladder", files={"video": ("clip.mp4", source.read_bytes())})
    commands = [call.args[0] for call in run.call_args_list if call.args[0][0] == "ffmpeg"]
    assert len(commands) == 1
    command = commands[0]
    assert command.count("-i") == 1
    assert command.count("-vf") == 4
    assert [command[i + 1] for i, flag in enumerate(command) if flag == "-b:v"] == [
        "5000k", "2800k", "1400k", "700k",
    ]
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/zip"
    with ZipFile(BytesIO(response.content)) as bundle:
        expected = {"1080p.mp4": (1920, 1080), "720p.mp4": (1280, 720),
                    "480p.mp4": (854, 480), "360p.mp4": (640, 360)}
        assert bundle.namelist() == list(expected)
        for name, dimensions in expected.items():
            path = bundle.extract(name, tmp_path)
            streams = json.loads(subprocess.check_output([
                "ffprobe", "-v", "error", "-show_streams", "-of", "json", path,
            ]))["streams"]
            video, = streams
            assert video["codec_name"] == "h264"
            assert (video["width"], video["height"]) == dimensions
            assert video["nb_frames"] == "5"


def test_encoding_ladder_invalid_video(client):
    assert client.post("/video/encoding-ladder").status_code == 422
    response = client.post("/video/encoding-ladder", files={"video": ("bad.mp4", b"invalid")})
    assert response.status_code == 422


def test_ladder_has_no_query_controls(client):
    route = client.get("/openapi.json").json()["paths"]["/video/encoding-ladder"]["post"]
    assert not route.get("parameters")


# Video: motion vectors

@pytest.mark.parametrize(
    "scale, shift, contrast, has_arrows",
    [(1.02, 0, 1, True), (0.98, 0, 1, True), (1.0, -0.5, 0.4, True), (1.0, 0, 1, False)],
    ids=["zoom-in", "zoom-out", "slow-low-contrast-pan", "stationary"],
)
def test_motion_arrows_are_rendered_in_the_download(client, tmp_path, scale, shift, contrast, has_arrows):
    textured_frame = (make_textured_frame() * contrast).astype(np.uint8)
    height, width = textured_frame.shape
    center = (width / 2, height / 2)
    frames = []
    for index in range(10):
        transform = cv2.getRotationMatrix2D(center, 0, scale ** index)
        transform[0, 2] += shift * index
        frames.append(cv2.warpAffine(textured_frame, transform, (width, height), borderMode=cv2.BORDER_REFLECT))
    source = tmp_path / "zoom.mp4"
    subprocess.run(
        [
            "ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "gray",
            "-s", f"{width}x{height}", "-r", "20", "-i", "-",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-g", "1", str(source),
        ],
        input=b"".join(frame.tobytes() for frame in frames), check=True,
    )
    with source.open("rb") as upload:
        response = client.post("/video/motion-vectors", files={"video": (source.name, upload)})
    assert response.status_code == 200, response.text
    output = tmp_path / "annotated.mp4"
    output.write_bytes(response.content)
    pixels = subprocess.check_output(
        [
            "ffmpeg", "-v", "error", "-ss", "0.3", "-i", str(output),
            "-frames:v", "1", "-pix_fmt", "rgb24", "-f", "rawvideo", "-",
        ],
    )
    red, green, blue = np.frombuffer(pixels, dtype=np.uint8).reshape(height, width, 3).transpose(2, 0, 1)
    yellow_pixels = np.count_nonzero((red > 170) & (green > 170) & (blue < 90))
    if has_arrows:
        assert yellow_pixels > 100
        if shift:
            assert int(min(red[88, 88], green[88, 88])) - int(blue[88, 88]) > 70
    else:
        assert yellow_pixels == 0


def test_motion_endpoint_returns_504_when_analysis_times_out(client, monkeypatch):
    def time_out(source, output):
        raise subprocess.TimeoutExpired("ffmpeg", 300)

    monkeypatch.setattr("practice2.architecture.app.main.visualize_motion_vectors", time_out)
    response = client.post("/video/motion-vectors", files={"video": ("input.mp4", b"video")})

    assert response.status_code == 504


def test_motion_endpoint_rejects_non_h264_upload(client, tmp_path):
    source = tmp_path / "mpeg4.mp4"
    subprocess.run(
        [
            "ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=64x48",
            "-frames:v", "1", "-c:v", "mpeg4", str(source),
        ],
        check=True,
    )
    with source.open("rb") as upload:
        response = client.post("/video/motion-vectors", files={"video": (source.name, upload)})

    assert response.status_code == 422


def test_motion_endpoint_enforces_upload_limit(client, monkeypatch):
    monkeypatch.setattr("practice2.architecture.app.main.MAX_VIDEO_UPLOAD_BYTES", 1)
    response = client.post("/video/motion-vectors", files={"video": ("input.mp4", b"video")})

    assert response.status_code == 413


# Video: GOP inspection and codec conversion

def test_video_gop(client, video_upload):
    response = client.post("/video/gop", files=video_upload)
    assert response.status_code == 200
    data = response.json()
    assert len(data["frames"]) == 105  # 21 seconds at 5 fps
    assert data["sequence"] == "".join(frame["type"] for frame in data["frames"])
    assert all(frame["size_bytes"] > 0 for frame in data["frames"])


@pytest.mark.parametrize(("codec", "video_codec", "audio_codec", "ext"), [
    ("VP8", "vp8", "opus", "webm"),
    ("VP9", "vp9", "opus", "webm"),
    ("H.265", "hevc", "aac", "mp4"),
    ("AV1", "av1", "opus", "webm"),
    ("AV1 Speedrun", "av1", "aac", "mp4"),
])
def test_convert_video(client, video_upload, tmp_path, codec, video_codec, audio_codec, ext):
    response = client.post("/video/codec-convert", params={"codec": codec}, files=video_upload)
    assert response.status_code == 200
    assert response.headers["content-type"] == f"video/{ext}"
    assert f".{ext}" in response.headers["content-disposition"]
    output = tmp_path / f"converted.{ext}"
    output.write_bytes(response.content)
    report = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(output),
    ]))
    streams = report["streams"]
    tags = {k.lower(): v for k, v in report["format"]["tags"].items()}
    comment = tags["comment"]
    assert f"{codec} | 128x72 | 5 fps" in comment
    assert f"Audio: {audio_codec.upper()}" in comment
    assert "Duration: 21." in comment
    bitrate = int(streams[0]["tags"]["BPS"] if ext == "webm" else streams[0]["bit_rate"])
    assert bitrate > 0 and f"Video: {bitrate} bps" in comment
    assert [s["codec_name"] for s in streams] == [video_codec, audio_codec]
    assert (streams[0]["width"], streams[0]["height"]) == (128, 72)


def test_conversion_options_and_validation(client, video_upload):
    route = "/video/codec-convert"
    param = client.get("/openapi.json").json()["paths"][route]["post"]["parameters"][0]
    assert param["name"] == "codec" and param["required"]
    assert param["schema"]["enum"] == ["VP8", "VP9", "H.265", "AV1", "AV1 Speedrun"]
    assert client.post(route, files=video_upload).status_code == 422
    assert client.post(route, params={"codec": "bad"}, files=video_upload).status_code == 422
    assert client.post(route, params={"codec": "VP8"}, files={"video": b"invalid"}).status_code == 422


# AI Check

@pytest.mark.parametrize(("model", "label"), [
    ("gemini", "Gemini 4 Neon"),
    ("claude", "Claude Sonnet 5.5"),
])
def test_ai_check_metadata_has_separate_swagger_entries(client, model, label):
    schema = client.get("/openapi.json").json()
    assert {"name": "AI Check"} in schema["tags"]
    operation = schema["paths"][f"/ai-check/video/metadata/{model}"]["post"]
    assert operation["tags"] == ["AI Check"]
    assert operation["summary"] == f"Seminar 2 · Exercise 10 · {label}"


def test_gemini_metadata_returns_flat_summary(client, video_upload):
    response = client.post("/ai-check/video/metadata/gemini", files=video_upload)
    assert response.status_code == 200
    metadata = response.json()
    assert metadata["filename"] == "clip.mp4"
    assert metadata["codec"] == "h264"
    assert metadata["duration_sec"] == pytest.approx(21)
    assert metadata["fps"] == 5


def test_gemini_metadata_falls_back_when_stream_fields_are_unavailable(monkeypatch):
    def probe(*args):
        return {
            "streams": [
                {"codec_type": "video", "codec_name": "mjpeg", "disposition": {"attached_pic": 1}},
                {
                    "codec_type": "video", "codec_name": "h264", "bit_rate": "N/A",
                    "avg_frame_rate": "0/0", "r_frame_rate": "30000/1001",
                },
            ],
            "format": {"bit_rate": "500000", "duration": "1.25"},
        }

    monkeypatch.setattr(video_metadata_ai, "probe_metadata", probe)
    metadata = video_metadata_ai.read_gemini_metadata("unused", filename="clip.mkv")
    assert metadata.codec == "h264"
    assert metadata.bitrate_bps == 500000
    assert metadata.duration_sec == 1.25
    assert metadata.fps == 29.97


def test_claude_metadata_returns_grouped_summary_and_raw_report(client, video_upload):
    route = "/ai-check/video/metadata/claude"
    response = client.post(route, files=video_upload)
    assert response.status_code == 200
    metadata = response.json()
    assert metadata["container"]["duration_s"] == pytest.approx(21)
    assert metadata["video"]["codec"] == "h264"
    assert metadata["audio"]["codec"] == "aac"

    response = client.post(route, params={"raw": "true"}, files=video_upload)
    assert response.status_code == 200
    report = response.json()
    assert report["format"]["filename"] == "clip.mp4"
    assert [stream["codec_type"] for stream in report["streams"]] == ["video", "audio"]
