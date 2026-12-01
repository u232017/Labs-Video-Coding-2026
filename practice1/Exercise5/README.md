# Exercise 5 — Docker Compose: JPEG resize service

This exercise runs two services with Docker Compose:

- **API (`api`)** — a FastAPI application that receives an image upload.
- **FFmpeg (`ffmpeg`)** — a small FastAPI service that invokes FFmpeg to resize the uploaded image.

The containers communicate over the Docker Compose network using HTTP. They also mount the same named volume, `shared_data`, at `/data`, so they can access the same image files.

```text
Exercise5/
├── README.md
├── docker-compose.yml
├── Exercise1/
│   ├── Dockerfile
│   └── main.py
└── Exercise2/
    ├── Dockerfile
    └── ffmpeg_server.py
```

The Compose file expects these exact folder names and build contexts: `./Exercise1` for the API and `./Exercise2` for the FFmpeg service.

## Requirements

- Docker Desktop (with the Docker Engine running), or Docker Engine with the Compose plugin.
- The Docker Compose command: `docker compose`.

No local Python installation or separate FFmpeg installation is required; both are installed in their respective container images.

## Build and start both containers

Open the Terminal in the `Exercise5` directory (the directory containing `docker-compose.yml`) and run:

```powershell
docker compose up --build
```

Docker Compose builds the two images and starts both services. Keep this terminal open to see their logs. On the first run, Docker may need to download the base images and install the dependencies.

To start the services in the background instead, use:

```powershell
docker compose up --build -d
```

## Verify that the containers are running

In another PowerShell window, from the same `Exercise5` directory, run:

```powershell
docker compose ps
```

Both `api_container` and `ffmpeg_container` should have a status of `Up`.

To inspect the logs:

```powershell
docker compose logs api
docker compose logs ffmpeg
```

To follow the logs while making a request:

```powershell
docker compose logs -f
```

## Test the API

### 1. Check the API health endpoint

Open this address in a browser:

```text
http://localhost:8000/health
```

Expected response:

```json
{"status":"ok"}
```

### 2. Check that the API can reach the FFmpeg service

Run this command from the `Exercise5` directory:

```powershell
docker compose exec api python -c "import urllib.request; print(urllib.request.urlopen('http://ffmpeg:8001/health').read().decode())"
```

Expected response:

```json
{"status":"ok"}
```

This test is executed from inside the API container. The hostname `ffmpeg` is the Compose service name, which Docker's internal network resolves to the FFmpeg container. Port `8001` is internal to the Compose network and does not need to be published to the host computer.

### 3. Resize an image

1. Open the interactive API documentation at `http://localhost:8000/docs`.
2. Find **POST `/resize`**.
3. Select **Try it out**.
4. Choose an image file in the `file` field.
5. Select **Execute**.

When processing succeeds, the API responds with the resized image. The FFmpeg service uses the filter `scale=640:480`.

The endpoint in this implementation is `/resize` (not `/image/resize`).

## How the containers work together

1. The browser uploads an image to the API through `http://localhost:8000/resize`.
2. The API generates a unique filename and writes the uploaded image to `/data`.
3. The API sends an HTTP request to `http://ffmpeg:8001/resize`, passing the filename as a query parameter.
4. The FFmpeg service reads the original image from `/data`, runs FFmpeg, and writes `resized_<filename>` to `/data`.
5. The API reads the processed file from the same shared volume and returns it to the browser as an image response.

The shared volume is declared in `docker-compose.yml` and mounted at `/data` in both services. The HTTP request sends the processing instruction and filename; the shared volume makes the actual image files accessible to both containers.

## Where the files are stored

Inside the containers, the shared volume is mounted at:

```text
/data
```

For each request, the original and resized files are stored there using names similar to:

```text
/data/<unique-filename>.jpg
/data/resized_<unique-filename>.jpg
```

`shared_data` is a Docker-managed named volume. It is not automatically a folder inside the `Exercise5` directory on Windows. The resized image is returned directly in the API response; it is not automatically saved to the host computer by this implementation.

## Useful Docker Compose commands

Run these from the `Exercise5` directory:

```powershell
# Build and start the services

docker compose up --build

# List running services

docker compose ps

# Show logs for the FFmpeg service

docker compose logs ffmpeg

# Show logs for the API service

docker compose logs api

# Stop and remove the containers and Compose network

docker compose down
```

The named volume is normally retained by `docker compose down`. To remove the volume and its stored files as well, use `docker compose down -v`. **This permanently deletes the data stored in that volume.**
