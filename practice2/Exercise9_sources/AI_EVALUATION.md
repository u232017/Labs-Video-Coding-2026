# Practice 2 · Exercise 9 · AI agent evaluation

I believe that it is safe to say that we've had a smooth time working with AI on these labs. We haven't had that many cases where our AI agent would misunderstand what we were trying to say or implement something else entirely. We also don't have screenshots about it, since we didn't think of taking them at the time the errors might've happened.

The biggest blunders that come to mind are the following: 

1. Hard-coding the Big Buck Bunny video in exercise 5 of seminar 2, pre-loading it, instead of having the user send it to the API. It took two corrective prompts to fix the issue.
2. Our biggest hurdle was probably also in seminar 2, with the MPEG's motion estimation that we were required to do for exercise 7. The solution provided didn't account for most of the movement in the image, so we had to sink 6 corrective prompts into our chat for a solution to come out that was to our satisfaction. The motion-vector history is particularly revealing because the agent reported successful motion checks more than once before the student observed missing or invisible vectors. They establish premature confidence in the results, while the validity of the result and the cause of the invisible arrows cannot be pinpointed from those reports alone.

Aside from those issues, we also faced problems regarding GitHub's Copilot AI, which at times we asked to make changes to our code so that it passed the checks that GitHub had in place. Some of those changes resulted in our code breaking and the API not working as it should. We managed to side-step those issues by asking our agents to change the code so that it worked but also got around GitHub's checks.

So, as we've established, the AI agents we made use of were very effective in our eyes, but mainly because we were careful about our prompts and how we used it and knew when to correct it when its interpretation veered away from what we wanted done. The worst errors occurred when the agent made assumptions about the intended workflow or introduced additional processing, both due to a lack of instruction. Which the fact that we only have two instances that really jump out at us is a testament to our own detailed prompt work.

