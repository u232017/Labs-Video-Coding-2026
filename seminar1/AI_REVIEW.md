# AI code review and unit tests for Seminar 1

Codex reviewed [first_seminar.py](first_seminar.py). The [pytest suite](test_first_seminar.py) reuses the earlier tests from Git history and adds an instance-call regression test. It covers three classes, six methods, and six standalone functions.

## Prompts used

These prompts come from the assignment request and follow-up messages in this session.

> Give your repo to an AI (ChatGPT, Claude, Copilot…) and ask for: (a) a **code review**, (b) **unit tests** for each class and method
Deliver **`AI_REVIEW.md`** with the **prompts** you used and a table: suggestion → accepted / rejected → **why**
The tests must run (**`pytest`**). If a test fails, whose fault is it: yours or the AI's? Make this for me please inside the seminar 1 folder

> why? you put an init main in exercises 8 and 9 and write staticmethods?

> please during talking to you add the prompts that i make you

> now run the unit tsts

> i want to see the results

> please this results write it in a new md

## Review decisions

| Suggestion | Decision | Why |
| --- | --- | --- |
| Put the Exercise 8 and 9 demos behind main guards. | Accepted | Import previously opened an image and could write files and invoke FFmpeg. Unit tests can now import the module from the repository root. |
| Declare both `ColorTranslator` methods static. | Accepted | Neither conversion uses instance state. The decorators preserve class calls and allow calls through an instance. |
| Mock the FFmpeg subprocess in `image_resize` tests. | Accepted | The tests verify command arguments, invalid options, and error propagation independently of FFmpeg and input images. |
| Check known coefficients and outputs for both encoders, alongside round-trip tests. | Accepted | Independent expected values can expose matching encoder and decoder mistakes that a round trip would miss. |
| Keep regression coverage for unsigned DCT input and empty run-length input. | Accepted | The current implementation converts pixels before subtracting 128 and returns zero runs for empty input. Both behaviors have direct assertions. |
| Fix the Exercise 8 reconstruction loop and regenerate its example outputs. | Rejected for this submission | Reconstruction starts before all block rows have been collected, and the code retains only the last quality's decoded blocks. The demo needs a separate integration check with images and FFmpeg. |
| Add validation for out-of-range quantization quality, unsupported DCT block shapes, and ragged zigzag matrices. | Rejected for this submission | The exercise leaves the invalid-input contract unspecified. For example, quality zero currently divides by zero, and the expected exception would need to be defined. |
| Rename `Runlenght_encode` and `Runlenght_decode`. | Rejected | Existing callers use those names. |

## Running the tests

Run from the repository root with pytest, NumPy, SciPy, Pillow, and PyWavelets installed.

```sh
pytest -q seminar1
```

All 52 cases passed. This workspace reported two warnings because pytest could not write to `.pytest_cache`. To run with caching disabled, use `pytest -q -p no:cacheprovider seminar1`. The suite verifies the FFmpeg command through a mock. The image demos were outside the unit test run.

## Who is responsible if a test fails?

Compare the assertion with the exercise's intended behavior. If the expectation is correct and the code returns a different result, the implementation is at fault. If the AI-generated expectation or fixture is wrong, the test is at fault. For example, exact equality in an RGB → YUV → RGB round trip would be a test error because the conversion uses rounded coefficients. The suite allows a small numerical tolerance. The person submitting the work is responsible for reviewing the assertions, fixing the appropriate code, and rerunning pytest.
