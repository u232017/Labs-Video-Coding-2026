# Exercise 10 — Defensive API review

| Scenario | Did it work? | Fix or existing control |
| --- | --- | --- |
| Upload above the image file size limit | A code review found that the API limited decoded pixels but did not check the uploaded file size. The boundary test now verifies HTTP 413 using a small fixture and a reduced test limit. | The shared image reader enforces a 64 MiB limit before decoding. |
| Unreadable image | The existing invalid-image test passed. The API returns HTTP 422. | The image reader accepts PNG and JPEG and catches decoding errors. |
| Client-supplied filename controls the filesystem path | No path from the uploaded filename was found in the reviewed handlers. This result is from code inspection. | The handlers use fixed names in temporary directories, and forwarded uploads use `input.png`. |
| Concurrent image processing | Code review found no application-level limit. A test reserved the available slot and verified that one extra request returned HTTP 503 with `Retry-After`, while `/health` still returned HTTP 200. Image processing resumed after the slot was released. Peak throughput was not measured. | Image routes now allow two active processing requests per process. The limit applies after multipart parsing and does not limit incoming upload traffic. |

The file size check runs after multipart parsing. It bounds decoding work and does not limit how much request data the server can receive or spool. The boundary test confirms that a file at the limit is accepted, a file above it is rejected, and the health endpoint still responds.

## Verification

```powershell
python -m pytest -c practice1/s1_refactor/pytest.ini practice1/s1_refactor/tests
```

74 tests passed with 88.06% line coverage.

Upload size fix: [`3c0e845`](https://github.com/u232017/Labs-Video-Coding-2026/commit/3c0e845). The concurrency fix is in the working tree.
