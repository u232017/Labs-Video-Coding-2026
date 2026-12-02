# PROMPTS.md — Exercise 5 (Docker Compose)

This file records the prompts used with ChatGPT while implementing and troubleshooting Exercise 5, together with summaries of the responses. The answers are summaries rather than verbatim transcripts; the original conversation contains the full exchange.

> **Reminder for the lab submission:** the lab asks you to save your prompts and record what you had to fix by hand. Review the manual-fixes section at the end and update it with the changes you actually make and verify.

### Prompt 1 — Organise the Exercise 5 project and connect the services

**Prompt (topic summary)**

> Help me set up Exercise 5 using my existing Exercise 1 API and Exercise 2 FFmpeg container, and show how the files and Docker Compose configuration should fit together.

**ChatGPT response (summary)**

- Keep the Exercise 1 API and Exercise 2 FFmpeg work in separate folders under `Exercise5`, with `docker-compose.yml` at the root of `Exercise5`.
- Use Compose build contexts `./Exercise1` and `./Exercise2`, relative to the directory containing `docker-compose.yml`.
- Configure the API to call the FFmpeg service using its Compose service name, `http://ffmpeg:8001`, rather than `localhost`.
- Mount the same named volume at `/data` in both containers so that the API can save an uploaded image and the FFmpeg service can read and process that same file.
- The API service publishes port `8000` to the host. The FFmpeg service can keep port `8001` internal to the Compose network.
- The API Dockerfile needs FastAPI and `httpx`; the FFmpeg service Dockerfile needs FFmpeg plus a small FastAPI/uvicorn HTTP server if using the HTTP-server approach.

### Prompt 2 — Correct the Dockerfiles and application code for the two-service design

**Prompt (topic summary)**

> Review my Exercise 1 and Exercise 2 Dockerfiles and Python files so the API can upload an image, ask the FFmpeg container to resize it, and return the result.

**ChatGPT response (summary)**

- The original Exercise 1 Dockerfile had a duplicate `FROM` instruction. The proposed cleaned-up version uses one Python base image, installs `fastapi[standard]` and `httpx`, copies `main.py`, exposes port `8000`, and starts FastAPI listening on `0.0.0.0`.
- The proposed API endpoint accepts an uploaded image, writes it into `/data` using a UUID-based filename, makes an HTTP request to `http://ffmpeg:8001/resize`, and returns the generated `resized_<filename>` file using `FileResponse`.
- For the HTTP-server design, the proposed Exercise 2 image installs FFmpeg and FastAPI/uvicorn, then starts `ffmpeg_server.py` on port `8001`.
- The FFmpeg service exposes a health endpoint and a `/resize` endpoint. It reads the input file from `/data`, runs FFmpeg to resize it, saves the output in the same shared volume, and returns the output filename.
- The Compose configuration defines both services and mounts the same named volume into both at `/data`.

### Prompt 3 — Docker Compose could not connect to the Docker engine

**Prompt (error reported)**

> When I run `docker compose up --build`, PowerShell reports that it failed to connect to the Docker API at `npipe:////./pipe/dockerDesktopLinuxEngine` and that the system cannot find the specified file.

**ChatGPT response (summary)**

- This indicated that the Docker CLI could not reach the Docker Desktop Linux engine; it was not yet an application-code or container-networking error.
- Start Docker Desktop and wait for its engine to finish starting.
- Check that Docker is using Linux containers, then run `docker version` and confirm that both the Client and Server sections appear.
- Retry `docker compose up --build` after the Docker engine is available.

### Prompt 4 — Interpret the first successful build and the FFmpeg startup traceback

**Prompt (topic summary)**

> I ran `docker compose up --build`; what does the output mean, and what should I fix when the FFmpeg container exits?

**ChatGPT response (summary)**

- The build output showed that both images built and Compose created the network, shared volume, and containers. The API started successfully.
- The FFmpeg container did not start because Python raised `TypeError: 'module' object is not callable` at `DATA_DIR = Path("/data")`.
- The likely cause was an incorrect `Path` import or a name conflict. Inspect `ffmpeg_server.py` and use `from pathlib import Path`; do not bind the `pathlib` module itself to the name `Path`.
- After correcting the file, rebuild the services with `docker compose down` and `docker compose up --build`.


## Prompt 5 — Check communication between the containers

**Prompt**

> How do I check whether the api and ffmpeg are communicating?

**ChatGPT response (summary)**

- Check that both Compose services are running with `docker compose ps`.
- Check the API health endpoint at `http://localhost:8000/health`.
- Use the FastAPI documentation at `http://localhost:8000/docs` to submit an image to `POST /resize`.
- Inspect the service logs with `docker compose logs -f api` and `docker compose logs -f ffmpeg`.
- A successful image resize, returning the processed image, is the strongest end-to-end evidence that the API reached the FFmpeg service. Merely seeing both containers running does not prove that they communicate.

## Prompt 6 — Diagnose the Bad Gateway response

**Prompt**

> Error: Bad Gateway
>
> Response body:
> ```json
> {
>   "detail": "FFmpeg service failed"
> }
> ```

**ChatGPT response (summary)**

- The response indicates that the API endpoint received the request, but the API could not get a successful response from the FFmpeg service.
- Check container states with `docker compose ps -a` and inspect the FFmpeg logs with `docker compose logs ffmpeg`.
- Inspect the complete `Exercise2/ffmpeg_server.py` file, especially its imports and `DATA_DIR` declaration, to identify why the service exits.

## Prompt 7 — Explain the container exit and project structure

**Prompt**

> I'm on exercise 5 of this lab session. So far, I have put all of the files in a folder called Exercise5. Inside the Exercise1 file there is its py file, as well as its dockerfile, same thing for the Exercise2 folder alongside these, Exercise5 also contains the docker-composed file. When I type docker compose ps -a with the server executed, I get the following message:
>
> ```text
> NAME               IMAGE              COMMAND                  SERVICE   CREATED          STATUS                      PORTS
> api_container      exercise5-api      "fastapi run main.py…"   api       41 minutes ago   Up 41 minutes               0.0.0.0:8000->8000/tcp, [::]:8000->8000/tcp
> ffmpeg_container   exercise5-ffmpeg   "uvicorn ffmpeg_serv…"   ffmpeg    41 minutes ago   Exited (1) 41 minutes ago
> ```
>
> There seems to be a problem where the ffmpeg doesn't stay up alongside the API, leading the containers to be unable to communicate and making it so the resize function in the API doesn't work.

**ChatGPT response (summary)**

- The uploaded `ffmpeg_server.py` was inspected and the exact bug was identified:
  ```python
  import pathlib as Path
  ```
  This binds the `pathlib` module to the name `Path`. The code later calls `Path("/data")` as though `Path` were the class.
- The correct import is:
  ```python
  from pathlib import Path
  ```
- The Compose file's `build: ./Exercise1` and `build: ./Exercise2` paths match the described folder layout, assuming the folders sit alongside `docker-compose.yml` inside `Exercise5`.
- After correcting the import, rebuild with:
  ```powershell
  docker compose down
  docker compose up --build
  ```
- Verify that both `api_container` and `ffmpeg_container` show `Up` in `docker compose ps`.
- Verify service-to-service networking from inside the API container with:
  ```powershell
  docker compose exec api python -c "import urllib.request; print(urllib.request.urlopen('http://ffmpeg:8001/health').read().decode())"
  ```
  The expected response is `{"status":"ok"}`.

---

## Lab requirement reminder

The lab instructions state that AI use is allowed, and that prompts should be saved in `PROMPTS.md` together with what was fixed by hand. They also specify that the Exercise 5 justification paragraph must be written by the student without AI. Write that paragraph yourself; it is intentionally not drafted here.
