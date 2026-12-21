# Practice 2 project rules

Read [the Practice 2 context](Exercise1_sources/AI_CONTEXT.md) before changing this lab.

- Work in `practice2/architecture`. Treat Seminar 2 as a reference. Keep imports under `practice2.architecture`.
- Keep HTTP validation in `app/main.py` and media operations in `services/`. Preserve existing upload fields, response formats and error codes unless the task changes them.
- Choose a check that exercises the change. For Compose edits, compare the resolved configuration before and after. For Python changes, run the lab tests and cover the changed behavior.
- Record each exercise's prompt, changes, checks and limitations in its own `PROMPTS.md`. Distinguish observed results from expected behavior.
- For media tasks, inspect the source before conversion. Use a new output path and verify the saved file with FFprobe. Record the command, measured values and pass criteria in the exercise's `log.md`. Keep large media files out of Git.
