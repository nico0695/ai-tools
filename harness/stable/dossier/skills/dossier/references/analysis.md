# Analysis

How to work on a simple analysis: a concrete question, with few sources and a direct result.

## Work

1. If it is going to be saved, open the unit now, as `SKILL.md` says. Then say in one line what you are going to
   check, and go on.
2. Contrast the conclusions with the code or the logs and cite the source, such as `src/catalog.js:42`. Keep apart
   what is verified, what is inferred and what is pending.
3. Stop if a finding contradicts the objective, if the scope has to grow, if the user has to choose between paths, or
   if an access, a fact or a test only the user can provide is missing. Present one decision at a time, with
   alternatives and a recommendation. Meanwhile, go on with what does not depend on the answer.

## Write

- Answer in the chat. Write a document only if the user asked for it or if the README is not enough to understand
  the result and go on.
- A document goes in the root of the unit. Its base structure is TL;DR, problem, how it works today, alternatives and
  recommendation, and pending items. Leave out what does not apply.
- Correct an error or a detail in place, without creating another document.

## End

When your work is finished, the unit is `waiting` if a validation or a decision of the user is missing, and `done` when
the user confirms the result or closes it. Choosing an option does not end it if there is still work for you, such as
defining the details. Not every decision has to be resolved to close it. You may suggest how to go on, without starting
it.
