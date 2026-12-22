# Practice 2 · Exercise 9 · AI agent evaluation

We evaluated the agents by comparing what they claimed with what we could reproduce. We counted corrective prompts where we had a conversation record and used commits to document the code changes. A single commit can contain several rounds of feedback.

## Seminar 2 — corrective prompts

1. Hard-coding the Big Buck Bunny video in exercise 5 of seminar 2, pre-loading it, instead of having the user send it to the API. It took two corrective prompts to fix the issue.
2. Our biggest hurdle was probably also in seminar 2, with the MPEG's motion estimation that we were required to do for exercise 7. The solution provided didn't account for most of the movement in the image, so we had to sink 6 corrective prompts into our chat for a solution to come out that was to our satisfaction. The motion-vector history is particularly revealing because the agent reported successful motion checks more than once before the student observed missing or invisible vectors. They establish premature confidence in the results, while the validity of the result and the cause of the invisible arrows cannot be pinpointed from those reports alone.

## GitHub Actions and Copilot — [PR #53](https://github.com/u232017/Labs-Video-Coding-2026/pull/53)

Our clearest example of an AI fix breaking a working feature came from the Monster Video Studio PR. We asked Copilot to address CodeQL warnings about file paths. The PR history contains eight commits labelled as potential fixes for this warning. That count measures commits, not individual prompts.

In [commit 771a1cf](https://github.com/u232017/Labs-Video-Coding-2026/commit/771a1cf), the agent rejected every stream asset path containing a slash. The master playlist still loaded, but it pointed the player to files such as `360p/index.m3u8`. The new check rejected those legitimate requests with HTTP 404, so playback failed.

We missed the regression because the [GitHub Actions workflow at merge time](https://github.com/u232017/Labs-Video-Coding-2026/blob/e468900/.github/workflows/codeql.yml) ran CodeQL without running pytest. We also initially checked only codec conversion locally. The existing playback tests would have caught the problem before we merged.

We asked the agent to fix the two failures. In [commit ae5e8d7](https://github.com/u232017/Labs-Video-Coding-2026/commit/ae5e8d7), it allowed the expected playlists and numbered segments under known resolution folders. It also added a test that places unexpected files on disk and verifies that the API still refuses to serve them.

We repeated the same focused pytest command on clean copies of both revisions.

| Revision | HLS with and without audio | Unexpected files |
|---|---|---|
| [PR #53 merge](https://github.com/u232017/Labs-Video-Coding-2026/commit/e468900) | Both failed with HTTP 404 | Test absent |
| [Corrective commit](https://github.com/u232017/Labs-Video-Coding-2026/commit/ae5e8d7) | Both passed | Passed |

```sh
python -m pytest practice2/architecture/tests/test_api.py -k "stream_ladder or stream_rejects" --no-cov -q --tb=short
```

## Exercise 7 — why we rejected [PR #59](https://github.com/u232017/Labs-Video-Coding-2026/pull/59)

Copilot implemented four video effects. All 82 tests passed, and the independent AI reviewer confirmed that the colors were correct on every frame of a short clip. But [issue #58](https://github.com/u232017/Labs-Video-Coding-2026/issues/58) also required users to control the output format and apply effects independently of resizing.

The reviewer sent a 320×180 VP9/WebM clip, requested VP9/WebM and omitted the resolution. The API returned HTTP 200 with a 640×360 H.264/MP4 file. The agent had reused the resize endpoint, which ignored the requested codec and container and applied its default dimensions. The tests checked the output that the agent had implemented, leaving these requirements untested.

We [rejected the merge](../Exercise7_sources/DECISION.md) at commit `8c993dd`. The most useful part of the [independent review](../Exercise7_sources/log.md#independent-review) was the extra test derived from the issue. Repeating the existing suite alone would have given us no reason to question the output.

## AV1 Speedrun — a premature confirmation

The agent told us that selecting AV1 would reveal a **Make it Speedrun** checkbox. We selected AV1 and sent a screenshot showing that the checkbox was missing. The agent had tested the conversion API and checked JavaScript syntax, but neither check demonstrated that we could select the option in the browser.

One corrective prompt led to a change in how the page displayed the checkbox. The agent then verified in Chrome that selecting AV1 revealed it, checking it selected AV1 Speedrun, and the option remained visible when the controls were disabled. [Commit 220e77f](https://github.com/u232017/Labs-Video-Coding-2026/commit/220e77f) records the final implementation. We could verify the fix, but we could not establish why the earlier page had failed to show the checkbox.

## Home page — a missing video in a fresh clone

When we asked the agent to exclude the 20-second video from Git, it verified that the workbench could convert an uploaded file without the sample. We then asked what would happen to the home page. Its player still requested `/video/sample`, which returned HTTP 404 without the local file. Our own copy of the video had masked the problem.

We asked the agent to use the bundled seven-second clip for the preview. [Commit 70fb13e](https://github.com/u232017/Labs-Video-Coding-2026/commit/70fb13e) records the switch to `/ui/bunny.mp4` and a regression test that checks the preview is available even when the sample endpoint returns 404. We caught this before committing the removal.

## Exercise 8 — a measurable improvement

In [commit 9b92aaf](https://github.com/u232017/Labs-Video-Coding-2026/commit/9b92aaf), the agent consolidated repeated upload validation, temporary file handling and frontend file selection. We compared the [before and after measurements](../Exercise8_sources/METRICS.md) using the same 76 tests. All passed on both revisions.

The source count fell from 3,682 to 3,580 lines, average cyclomatic complexity fell from 3.93 to 3.37, and Python coverage rose from 85.75% to 89.16%. We also checked whether extracting functions had merely lowered the average. Radon counted seven more blocks, yet their combined complexity fell from 389 to 357. That gave us stronger evidence that the refactor simplified the code.

## What we learned

The agent was most useful when we gave it a reproducible failure and a clear description of what had to keep working. For future PRs, we would run pytest alongside CodeQL and check the actual output before accepting the agent's claim that a fix works.

