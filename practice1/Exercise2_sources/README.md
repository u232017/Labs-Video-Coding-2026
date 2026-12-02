## 1. Build the Docker Image

Open PowerShell and navigate to the Exercise2 directory, where the Dockerfile is located.

Build the image using:

```powershell
docker build -t practice2-ffmpeg .
```

Explanation:

- `docker build`: Builds a Docker image.
- `-t practice2-ffmpeg`: Assigns the name `practice2-ffmpeg` to the image.
- `.`: Uses the current directory as the build context.

## 2. Run FFmpeg Inside the Container

To verify that FFmpeg is installed and working inside the container, execute:

```powershell
docker run --rm practice2-ffmpeg -version
```

This command:

- Creates and runs a temporary container.
- Executes FFmpeg with the `-version` argument.
- Displays the installed FFmpeg version and configuration.
- Automatically removes the container after execution because of `--rm`.

A successful execution should display the FFmpeg version and its configuration information.

## 3. Additional Commands

To list the Docker images available locally:

```powershell
docker images
```

To check Docker containers:

```powershell
docker ps -a
```

To display FFmpeg's available options:

```powershell
docker run --rm practice2-ffmpeg -h
```

## 4. Expected Result

The exercise is complete when:

- The Docker image builds successfully.
- FFmpeg runs inside the Docker container.
- The `docker run --rm practice2-ffmpeg -version` command displays the version information successfully.