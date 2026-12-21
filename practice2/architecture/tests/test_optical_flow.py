import subprocess
import sys
from time import monotonic

import cv2
from fastapi.testclient import TestClient
import numpy as np
import pytest

from practice2.architecture.app.main import app
from practice2.architecture.services.videos.optical_flow import (
    GRID_LINE,
    LOCAL_ARROW,
    SCENE_ARROW,
    fit_scene_motion,
    motion_grid,
    render_motion_overlay,
    track_features,
)
from practice2.architecture.services.videos.video_motion_estimation import write_optical_flow


@pytest.fixture
def grid():
    return motion_grid(384, 216)


@pytest.fixture
def textured_frame():
    pixels = np.random.default_rng(42).integers(16, 236, (216, 384), dtype=np.uint8)
    return cv2.GaussianBlur(pixels, (5, 5), 0)


@pytest.mark.parametrize(
    "scale, horizontal_shift",
    [(1.0, -4.0), (1.03, 0.0), (0.97, 0.0), (1.0, 0.0)],
    ids=["pan", "zoom-in", "zoom-out", "stationary"],
)
def test_scene_motion_recovers_translation_and_scale(textured_frame, scale, horizontal_shift):
    height, width = textured_frame.shape
    center = (width / 2, height / 2)
    expected = cv2.getRotationMatrix2D(center, 0, scale)
    expected[0, 2] += horizontal_shift
    current = cv2.warpAffine(textured_frame, expected, (width, height), borderMode=cv2.BORDER_REFLECT)

    starts, ends = track_features(textured_frame, current)
    transform = fit_scene_motion(starts, ends, width, height)

    assert transform is not None
    assert transform[0, 0] == pytest.approx(scale, abs=0.006)
    assert transform @ [*center, 1] == pytest.approx(
        [center[0] + horizontal_shift, center[1]], abs=0.5,
    )


@pytest.mark.parametrize(
    "scale, shift, contrast, has_arrows",
    [(1.02, 0, 1, True), (0.98, 0, 1, True), (1.0, -0.5, 0.4, True), (1.0, 0, 1, False)],
    ids=["zoom-in", "zoom-out", "slow-low-contrast-pan", "stationary"],
)
def test_motion_arrows_are_rendered_in_the_download(textured_frame, tmp_path, scale, shift, contrast, has_arrows):
    textured_frame = (textured_frame * contrast).astype(np.uint8)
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
    with TestClient(app) as client, source.open("rb") as upload:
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


def test_motion_in_one_part_of_the_frame_stays_local_and_centered(textured_frame, grid):
    previous = np.full_like(textured_frame, 128)
    previous[50:100, 50:100] = textured_frame[50:100, 50:100]
    current = np.roll(previous, 5, axis=1)
    overlay = render_motion_overlay(previous, current, grid)
    local_pixels = np.all(overlay == LOCAL_ARROW, axis=2).astype(np.uint8)
    count, labels = cv2.connectedComponents(local_pixels)
    assert count > 1
    x_edges, y_edges = grid
    x_centers = np.rint((x_edges[1:] + x_edges[:-1]) / 2).astype(int)
    y_centers = np.rint((y_edges[1:] + y_edges[:-1]) / 2).astype(int)
    assert set(labels[np.ix_(y_centers, x_centers)].flat) == set(range(count))
    assert not np.any(np.all(overlay == SCENE_ARROW, axis=2))


def test_blank_frames_do_not_create_arrows(textured_frame, grid):
    blank = np.full_like(textured_frame, 128)
    overlay = render_motion_overlay(blank, blank, grid)
    assert np.array_equal(overlay, render_motion_overlay(None, None, grid))


def test_full_hd_grid_shows_individual_macroblocks():
    x_edges, y_edges = motion_grid(1920, 1080)

    assert (len(x_edges) - 1, len(y_edges) - 1) == (120, 68)


def test_motion_endpoint_returns_504_when_analysis_times_out(monkeypatch):
    def time_out(source, output):
        raise subprocess.TimeoutExpired("ffmpeg", 300)

    monkeypatch.setattr("practice2.architecture.app.main.visualize_motion_vectors", time_out)
    with TestClient(app) as client:
        response = client.post("/video/motion-vectors", files={"video": ("input.mp4", b"video")})

    assert response.status_code == 504


def test_analysis_stops_when_decoder_produces_no_frames_before_deadline(tmp_path, grid):
    decoder = [sys.executable, "-c", "import time; time.sleep(30)"]

    with pytest.raises(subprocess.TimeoutExpired):
        write_optical_flow(decoder, tmp_path / "flow.pngs", monotonic() + 0.25, grid)


def test_motion_endpoint_rejects_non_h264_upload(tmp_path):
    source = tmp_path / "mpeg4.mp4"
    subprocess.run(
        [
            "ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=64x48",
            "-frames:v", "1", "-c:v", "mpeg4", str(source),
        ],
        check=True,
    )
    with TestClient(app) as client, source.open("rb") as upload:
        response = client.post("/video/motion-vectors", files={"video": (source.name, upload)})

    assert response.status_code == 422


def test_analysis_reports_decoder_errors(tmp_path, grid):
    decoder = [sys.executable, "-c", "raise SystemExit('decode failed')"]

    with pytest.raises(subprocess.CalledProcessError) as failure:
        write_optical_flow(decoder, tmp_path / "flow.pngs", monotonic() + 10, grid)

    assert b"decode failed" in failure.value.stderr


def test_analysis_produces_only_the_grid_if_no_frame_is_sampled(tmp_path, grid):
    overlay = tmp_path / "flow.pngs"
    write_optical_flow([sys.executable, "-c", "pass"], overlay, monotonic() + 10, grid)

    frame = cv2.imdecode(np.frombuffer(overlay.read_bytes(), dtype=np.uint8), cv2.IMREAD_UNCHANGED)
    assert frame is not None
    assert tuple(frame[32, 48]) == GRID_LINE
    assert not np.any(frame[40, 40])


def test_motion_endpoint_enforces_upload_limit(monkeypatch):
    monkeypatch.setattr("practice2.architecture.app.main.MAX_VIDEO_UPLOAD_BYTES", 1)
    with TestClient(app) as client:
        response = client.post("/video/motion-vectors", files={"video": ("input.mp4", b"video")})

    assert response.status_code == 413
