from io import BytesIO
from random import Random
import subprocess
from threading import BoundedSemaphore

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from practice2.architecture.app import main
from practice2.architecture.app.main import app
from practice2.architecture.services.videos import video_metadata_ai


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


def test_openapi_lists_codec_comparison(client):
    response = client.get("/openapi.json")
    assert response.status_code == 200
    assert "post" in response.json()["paths"]["/image/compare-codecs"]


def test_rgb_to_yuv(client):
    response = client.post("/color/rgb-to-yuv", json={"r": 255, "g": 0, "b": 0})
    assert response.status_code == 200
    assert response.json() == pytest.approx({"y": 76.245, "u": -37.51815, "v": 156.825})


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


def test_mini_jpeg_returns_size_and_psnr(client, image_upload):
    response = client.post("/jpeg/encode", params={"quality": 50}, files=image_upload)
    assert response.status_code == 200
    result = response.json()
    assert result["size_bytes"] > 0
    assert result["psnr_db"] > 0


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


@pytest.mark.parametrize(("route", "params"), [
    ("/image/resize", {"factor": 3}),
    ("/image/chroma", {"sampling": "4:1:1"}),
    ("/jpeg/encode", {"quality": 0}),
    ("/image/compare-codecs", {"target_size_bytes": 0}),
])
def test_image_endpoints_reject_invalid_parameters(client, image_upload, route, params):
    assert client.post(route, params=params, files=image_upload).status_code == 422


def test_invalid_image_is_rejected(client):
    response = client.post("/jpeg/encode", files={"image": ("bad.png", b"invalid")})
    assert response.status_code == 422
    assert response.json()["detail"] == "Expected a readable PNG or JPEG"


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
