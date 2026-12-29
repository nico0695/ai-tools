# Session prompt

## Contract

The monitor, the validation and the close depend only on these three points, so every prompt imposes
them, whatever the review skill is:

1. The session writes a single report file, at the given path, complete and only when it finishes.
2. The report has a line `verdict: <value>`, with one of the values below and no text after it. The
   monitor does not accept `verdict: pass (2 notes)`.
3. Each finding has its location (`file:line`), failure scenario, evidence and origin.

| Verdict | When the review skill does not define its own |
|---|---|
| `fail` | There is at least one blocking finding |
| `pass_with_warnings` | There are only notes |
| `pass` | There are no findings |
| `unavailable` | The review could not be completed |

## What each protocol adds

This table is the only place with rules about a specific review skill.

| Protocol | Suffix | Add to the prompt |
|---|---|---|
| `4r-review` | `4r` | Saving the ledger is already authorized, at the report path: save it without asking, and skip the closing question. If the change turns out to be trivial, write the ledger anyway |
| `judgment-day` | `jd` | Save the ledger without asking, at the report path. Leave any contradiction open, with both sides in full, and do not ask about it. If one of the two readings cannot be obtained, save the ledger with `verdict: unavailable` |
| `standard-code-review` | `std` | Save the report to the file, in addition to showing it, and end it with the `verdict:` line that corresponds in the verdict table |
| Any other | Its name, in lowercase with hyphens | Save the report to the file and end it with the `verdict:` line that corresponds in the verdict table |

A `judgment-day` ledger with open contradictions says `fail`. That verdict is provisional: the user
resolves the contradictions in phase 8.

## Template

Write it in the user's language and replace every `<placeholder>`. Keep paths, SHAs, skill names, the
word `verdict` and its values as they are. Drop the lines that do not apply. Copy the verdict table
into the prompt for the protocols that mention it.

```markdown
# Review of <target>: <PR title, or KEY>

Review this change and save the report. Speak to me in <language>.

## Paths
- Worktree (current folder): `<worktree>`
- Code to review: `<path of the target inside the worktree>`
- Report: `<report path>`

## Reference
- Range: `<merge-base SHA>..<head SHA>`. It starts at the merge-base with `<base branch>`.
- Expected size: <N> files, +<A>/-<D>.

## Limits
They also apply to your subagents.
- Write only the report. Do not change the worktree, the submodule or any other file, not even
  through the shell.
- Git is read-only.
- Describe the fixes, do not apply them. Do not run builds or tests, or install dependencies.
- Do not publish anything to any service.
- In the review folder, read only this file and `context.md`.
- `.claude/skills/<copied skills>` are part of the environment, not of the PR. Do not review them.
- If something forces you out of these limits, stop and ask here.

## Steps
1. Check with `git rev-parse HEAD`, in the code to review, that it is at `<head SHA>`. If it is not,
   stop and say so.
2. Read `<review folder>/context.md`. The description is what the author claims: check it against the
   code. Any conflict with the base is already recorded there; do not resolve it.
3. Run the `<skill>` skill on the range. Project standards: `<path to CLAUDE.md or AGENTS.md>`.
4. To understand callers and contracts you can read <other code>. Do not review it.
5. For each finding give `file:line`, a concrete failure scenario, the evidence, and whether this PR
   introduces it, activates it, worsens it or it already existed. What already existed does not
   block. No style findings. What you could not check goes as not verified.
6. <What the protocol adds>
7. Write the report once, complete, when the review is finished. It has to include the line
   `verdict: <value>`, where the value is `pass`, `pass_with_warnings`, `fail` or `unavailable`. Put
   nothing after the value on that line.
8. Close in the chat with the verdict, the blocking findings and what was not verified. Leave the
   session open.
```

**Do not put in the prompt:**

- What you suspect, or where you would look first.
- That another session, protocol or earlier round exists. Two readings are worth more when neither
  one knows about the other. For the same reason, the session does not read the rest of the review
  folder.

## Before showing it

- Every placeholder is filled, and the range has full SHAs.
- The report path is `<review folder>/rN-<sha7>-<suffix>.md`, inside the repo's subfolder if there are
  two targets. It is the same one the monitor will receive, and the file does not exist yet.
- It has the protocol's row, and only that row.
