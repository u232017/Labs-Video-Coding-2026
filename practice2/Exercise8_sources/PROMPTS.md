# Practice 2 · Exercise 8 · AI refactoring

## My prompt

> I'm on exercise 8, so I need you to reduce and improve the code, as well as measure the before and after like in the pdf.

## Agent response

Refactored the Practice 2 application by sharing video upload validation, temporary-file staging, download cleanup, local processing error handling, image processing and frontend file-selection and timing logic.

The application has 102 fewer lines of source code according to cloc, the average cyclomatic complexity decreased from 3.93 to 3.37, and Python test coverage improved from 85.75% to 89.16%. All 76 existing tests passed in both measurements. The OpenAPI schema is identical to the baseline.

The [before-and-after metrics and Git diff statistics](METRICS.md) contain the measured values, explanation of the changes, reproducible commands and verification results. Docker rebuilds and interactive browser playback were not verified during this session.
