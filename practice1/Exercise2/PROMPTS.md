### Prompt 1 — Running the seminar exercise

**Prompt**

> How do I do this? Exercise 1 of seminar 1 refers only to: "Install the latest FFmpeg on your laptop".

**AI response**

Interpreted the supplied exercise material as asking for an FFmpeg Docker container. Suggested creating an `Exercise2` folder with a Dockerfile based on `jrottenberg/ffmpeg:latest`, using `ENTRYPOINT ["ffmpeg"]`, building an image, and checking it with `docker run --rm ... -version`.

**Manual work / verification**

- [ ] Confirm the exact exercise number/title in the seminar material. The later P1 PDF describes Exercise 2 as creating a container whose only job is running FFmpeg; the basic deliverable is a Dockerfile and `docker run ... ffmpeg -version` output.

### Prompt 2 — Whether to reuse Docker from Exercise 1

**Prompt**

> Looking at the complete practice PDF, should I use the Docker that I've already got? In the long-run is it better to just stick to the environment created in Exercise 1?

**AI response**

Reviewed the supplied practice PDF. Recommended keeping the same Docker Desktop installation and repository, while creating separate images/containers for separate services. The PDF's architecture and Exercise 5 describe an API container communicating with a separate FFmpeg container through Docker Compose and potentially a shared volume.

**Manual work / verification**

- [ ] Keep both services in the same project/repository, but keep their Dockerfiles and runtime containers separate.

### Prompt 3 — Container name conflict

**Prompt**

> Why is this happening: `docker run -d -p 8000:8000 --name practice1-container practice1-api` reports that the container name `/practice1-container` is already in use. I've only changed the location of `main.py` and `Dockerfile` to an Exercise1 folder.

**AI response**

Explained that Docker container names must be unique and that moving source files does not remove a previously created container. Initially suggested removing and recreating the container if a new one was needed.

**Manual work / verification**

- [ ] Record whether the existing container was reused or recreated after moving the files.

### Prompt 4 — README for the FFmpeg container

**Prompt**

> Create a README file .md showing how to set up and run the ffmpeg docker container.

**AI response**

Drafted a `README.md` describing prerequisites, the project structure, the Dockerfile, building the image with `docker build`, running `ffmpeg -version` in a temporary container, and checking images/containers. It used the image name `practice2-ffmpeg` in its examples.

**Manual work / verification**

- [ ] Save the README in the Exercise 2 folder and make sure its image name matches the one actually built.

### Prompt 5 — Docker daemon connection error

**Prompt**

> `docker run --rm practice1-ffmpeg -version` and `docker start practice1-ffmpeg` fail with: `failed to connect to the docker API at npipe:////./pipe/dockerDesktopLinuxEngine ... The system cannot find the file specified`.

**AI response**

Explained that the Docker CLI could not reach Docker Desktop's Linux engine, commonly because Docker Desktop was not running or WSL 2 had not started correctly. Suggested opening Docker Desktop, checking `docker info`, checking `wsl --status` and `wsl --list --verbose`, and using `wsl --shutdown` only as a troubleshooting step before reopening Docker Desktop.

**Manual work / verification**

- [ ] Later output from `docker images` showed that Docker was available again and listed the API and FFmpeg images.

### Prompt 6 — Make FFmpeg resize an image when run

**Prompt**

> I want the dockerfile to resize a given image when we run it. Tell me what to change in the file and how to run it whenever I want.

**AI response**

Suggested keeping the Dockerfile generic so the image can be reused for different inputs and dimensions:

```dockerfile
FROM jrottenberg/ffmpeg:latest

WORKDIR /data

ENTRYPOINT ["ffmpeg"]
```

Recommended building the image once, mounting a host folder into the container with `-v`, and passing the input, scale filter, and output filename as arguments to `docker run`.

**Manual work / verification**

- [ ] Record the final Dockerfile contents and image tag used on the computer.

### Prompt 7 — Image tag not found

**Prompt**

> Running the resize command reports `Unable to find image 'practice2-ffmpeg:latest' locally` and `pull access denied`.

**AI response**

Explained that Docker could not find a local image with that exact tag and suggested building it from the Exercise2 directory:

```powershell
docker build -t practice2-ffmpeg .
```

Then verify the exact tag with `docker images` before running the container.

**Manual work / verification**

- [ ] The later `docker images` output listed `practice2-ffmpeg:latest`, confirming that this image tag existed at that point.

### Prompt 8 — Output file already exists

**Prompt**

> FFmpeg reads `input/sonk.jpg`, but reports `File 'output/sonk-resized.jpg' already exists. Overwrite? [y/N]` and exits without overwriting.

**AI response**

Explained that FFmpeg does not overwrite existing output files by default. Suggested adding `-y` before `-i` to allow overwriting, or choosing a different output filename. Also noticed that FFmpeg identified the file contents as PNG even though the filename ended in `.jpg`, and recommended using a matching extension.

Example:

```powershell
docker run --rm -v "$($PWD.Path):/data" -w /data practice1-ffmpeg -y -i "input/sonk.jpg" -vf "scale=500:-1" "output/sonk-resized.jpg"
```

**Manual work / verification**

- [ ] Verify whether the source image is actually PNG or JPEG and use a matching extension.
- [ ] Run the command with `-y` or a new output filename and confirm the output file is created.

