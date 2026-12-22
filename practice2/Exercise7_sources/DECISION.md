# Exercise 7 · AI pipeline

[Issue #58](https://github.com/u232017/Labs-Video-Coding-2026/issues/58) · [Pull request #59](https://github.com/u232017/Labs-Video-Coding-2026/pull/59) · [Independent AI review](REVIEW.md) · [Prompts](PROMPTS.md) · [Test evidence](log.md#independent-review)

## Our decision

**We decided to reject the merge of PR #59 at commit `8c993dd`.**

The four color effects worked across the entire test clip, and all 82 automated tests passed. However, issue #58 also requires control over the output codec and format and the ability to apply effects independently of resizing.

The independent review showed that requesting VP9/WebM returned H.264/MP4. A 320×180 clip also became 640×360 when no resolution was specified. A user who only wants a color effect could therefore receive a file with different dimensions and a different playback format.

We would reconsider the PR once users can retain the source dimensions, select a supported codec and container, and automated tests verify both behaviors.

## Review record

GitHub Copilot implemented the feature. OpenAI Codex performed the independent review locally. The linked review file contains the findings. We made the final decision after reviewing the findings.
