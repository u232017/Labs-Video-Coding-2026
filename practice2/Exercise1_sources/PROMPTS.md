# Practice 2 · Exercise 1 · Level up your agent

**My prompt**

> Start from our Seminar 2 agent setup, improve it for Practice 2 and use it to complete a real task. Save the setup and the first task log.

**What we improved**

The [Seminar 2 context](../../seminar2/Exercise1_sources/AI_CONTEXT.md) still points to Practice 1 for several commands. We wrote a [Practice 2 guide](AI_CONTEXT.md) with the current package, video inputs, Docker commands and a reusable task prompt. We put [AGENTS.md](../AGENTS.md) at the root of Practice 2 so the rules also apply when the agent works inside the API folder.

## First video task · Resize Big Buck Bunny

**My prompt**

> Improve the setup again and give the agent a real task, such as changing the resolution of Big Buck Bunny. Save the execution log in log.md.

**Agent response (summary)**

We chose 640×360 to double both dimensions while keeping the original aspect ratio. The agent added a video task prompt to the [agent guide](AI_CONTEXT.md).

**My follow-up**

> Remove the extra script. Use the existing implementation and save the log in log.md.

The agent removed the helper and repeated the conversion directly through `POST /video/resolution`. The [execution log](log.md) records the request and FFprobe checks.

## Earlier setup work · Give the Docker project a clear name

We chose this task after seeing our previous project name, `s1_refactor`, in Docker Desktop. We wanted our teacher to be able to identify Practice 2 when starting it from a fresh checkout.

**Task prompt we used as a brief**

> Check which project name Docker Compose chooses for Practice 2. Make it default to `practice2` without changing the API or worker configuration. Verify the result without stopping the running lab.

**Agent actions and results**

1. We checked the resolved configuration. The default name was `structure`, taken from the folder. The running project had been started with an explicit name using `-p s1_refactor`.
2. The agent added `name: practice2` at the top of [compose.yaml](../architecture/compose.yaml).
3. The agent compared the full `services` section of the resolved JSON before and after the edit. Both sections were identical, including the port, volumes and health check.

| Check | Observed result |
| --- | --- |
| Default project name | `structure` → `practice2` |
| Services | `ffmpeg` and `api` |
| Default image names | `practice2-ffmpeg` and `practice2-api` |
| Published API port | `127.0.0.1:8000` |

**How to repeat the checks from the repository root**

```powershell
$f = 'practice2/architecture/compose.yaml'
(docker compose -f $f config --format json | ConvertFrom-Json).name
docker compose -f $f config --services
docker compose -f $f config --images
```

These checks confirmed the new default without restarting Docker containers. The existing project keeps its old name. To see the new group in Docker Desktop, start the project without a `-p` override once port 8000 is free.

## Follow-up · What changed and why?

**My prompt**

> What did you do and why?

**Agent response (summary)**

The guide gives the agent the current paths and examples. The project rules explain where to make changes and how to verify them. We chose the Docker name as a first task because the previous name made it hard to tell which lab was running. The change left the API endpoints and algorithms untouched.

## Follow-up · Document Practice 2

**My prompt**

> Update the README and keep adding these requests to the prompt log.

**Agent response (summary)**

Updated the [repository README](../../README.md#practice-2) with links to the exercise files, Docker startup and shutdown commands, a health check, Swagger examples and the test command. Documented how to use an uploaded video when the sample is missing. Checked the local links and confirmed that Compose resolves the image names to `practice2-api` and `practice2-ffmpeg`. The running containers were left unchanged.


## Follow-up · Update the architecture guide

**My prompt**

> Use the existing README as the starting point and update the diagram, architecture and examples to match Practice 2.

**Agent response (summary)**

Reworked the existing architecture section and Mermaid diagram around the two Practice 2 containers. Kept the image examples, added video requests and updated local startup, Docker and test commands. Checked the routing logic in `app/main.py`, verified the local documentation links and found all 16 paths from the running OpenAPI schema in the README. The curl examples were not run individually.


## Follow-up · Organize the service modules

**My prompt**

> Group the files in services by purpose. For example, put the image files in an images folder.

**Agent response (summary)**

Moved 20 Python modules into `images`, `videos`, `color` and `compression`. Updated the API, mini-JPEG and test imports, the README and the agent guide. The full Docker test suite passed all 102 tests with 82.84% coverage and one Starlette deprecation warning. The checks ran in a temporary container.

## Follow-up | Save the JSON responses

> Put the actual JSON responses in log.md.

The resize request returned an MP4. We submitted the original and resized videos to `POST /video/metadata` and saved both JSON responses in [log.md](log.md).


## Follow-up | Record test results

> Add the test results to log.md.

We ran the full Practice 2 suite in Docker and added the command, coverage and Starlette warning to [log.md](log.md).


## Follow-up | Rename the Practice 2 folder

> Rename the folder from structure to architecture.

Updated the Python imports, Dockerfiles, pytest configuration and documentation. Both Compose services resolved correctly and all 102 tests passed from the new folder. See the [test log](log.md).
