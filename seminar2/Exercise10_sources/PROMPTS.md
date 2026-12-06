# Seminar 2 Exercise 10 prompts and answers

## 1. Integrate the Claude and Gemini metadata implementations

**User**

> I want to include two new implementations of exercise 4 into the API in its own separate category called "AI Check", these would be labled as Seminar 2  · Exercise 10 · Gemini 4 Neon and Claude Sonnet 5.5 respectively. Remove any of the new files that are redundant to our already existing implementation in the repository and integrate those that you're able to. Prioritize making changes to the new code over the one that already exists in the repo.

The prompt included `Exercise4_ClaudeSonnet5.5.zip` and `Exercise4_Gemini4Neon.zip`.

**Assistant**

Added both Exercise 4 implementations under **AI Check** in Swagger:

| Swagger label | Endpoint | Output |
|---|---|---|
| Seminar 2 · Exercise 10 · Gemini 4 Neon | `POST /ai-check/video/metadata/gemini` | Flat metadata summary with the upload filename |
| Seminar 2 · Exercise 10 · Claude Sonnet 5.5 | `POST /ai-check/video/metadata/claude` | Container, video, and audio summaries, with `?raw=true` for the FFprobe report |

Both accept uploads in the `video` field and reuse the app’s upload handling, FFprobe, and HTTP worker. I left the redundant standalone apps and Docker files out of the repository. The original Exercise 4 endpoint keeps its existing response format.

All **102 tests passed** with **85.45% coverage**. I also verified both endpoints through a local HTTP worker. Docker startup remains unverified. If you’re using Compose, rebuild Seminar 2 and refresh `/docs`.

## 2. Compare the implementations and their results

**User**

> Make a comparison file COMPARISON.md in the Exercise10_sources folder where you compare the differences in implementation of the exercise between claude and gemini, structure this comparison in a table. Explain what each did wrong and what they did right and what you had to fix exactly to get their implementations to work with the repo's existing implementation of the exercise. You can use the PROMPTS.md files from each of them as additional context, both present in the Exercise10_sources folder. Also compare their results with eachother and with the result the API produced, their results are in the E10_sources folder, while the API's is in the E4_sources folder

**Assistant**

Created [Exercise 10’s COMPARISON.md](COMPARISON.md). It uses two tables to compare what Claude and Gemini did well, what needed fixing for this repository, and how their saved outputs compare with the original Exercise 4 API.

I verified the values against all four saved responses. The shared measurements agree, with Gemini rounding duration to three decimal places.
