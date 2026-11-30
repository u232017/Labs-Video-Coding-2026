from io import BytesIO

from fastapi.testclient import TestClient
from PIL import Image

from practice1.s1_refactor.app.main import app


def test_resize_returns_jpeg_from_ffmpeg():
    source = BytesIO()
    Image.new("RGB", (32, 24), "red").save(source, format="PNG")

    with TestClient(app) as client:
        response = client.post(
            "/images/resize",
            params={"factor": 2, "algorithm": "lanczos"},
            files={"image": ("source.png", source.getvalue(), "image/png")},
        )

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/jpeg"
    with Image.open(BytesIO(response.content)) as image:
        assert image.format == "JPEG"
        assert image.size == (16, 12)
