# Outputs

The templates are structure. Write headings and prose in the user's language, keep the file names,
and drop any section that would be empty. Each fact lives in one file; the others point to it.

In the names of files, folders and terminals, `<target>` is the folder name of the repo's main checkout
or of the submodule.

## README.md

The card of the review: what someone needs to resume it or close it in another conversation.

```markdown
---
status: active            # active | done | closed
created: YYYY-MM-DD
updated: YYYY-MM-DD
ticket: <key>
pr: <number>
branch: <pr-branch>
base: <base-branch>
---

# <KEY>: <PR title>

## Summary
<what was reviewed, the result, and what blocks the merge>

## Next step
<one action, and who has to do it>

## Created by the skill
| What | Value | State |
|---|---|---|
| Worktree | `<path>` | open / deleted |
| Branch | `<name>`, created at `<full SHA>` | open / deleted |
| Submodule | `<path>`, left at `<full SHA>` | |
| Terminal: <target> <suffix> | `<handle>` | open / closed |
| Terminal: came with the worktree | `<handle>` | open / closed |
| Copied review skills | `<names>` | |
| Dependencies | `<folder>`, `<command>` | |

## Files
- `<file>`: <what it has>

## Log
| Round | Target | Range | Protocol · model · effort | Verdict |
|---|---|---|---|---|
| r1 | <target> | `<merge-base SHA>..<head SHA>` | <protocol> · <model> · <effort> | <verdict, or "no verdict"> |

- YYYY-MM-DD: <what happened>
```

Update it when something is created, closed or finished, not only at the end: it is the only record
of what has to be cleaned up. Mark a deleted item as deleted instead of removing its row. In the log,
add the row of a session when it ends and do not rewrite it: if its verdict changes later, add an entry.

## context.md

The sessions read this file, so it has only facts. Leave out what you suspect, what you think of the
change, how you would solve a conflict, and any mention of protocols, sessions or earlier rounds.

```markdown
# Context: <KEY>

## References
| Target | Base | Merge-base | Head | Size |
|---|---|---|---|---|
| <target> | `<branch>` `<full SHA>` | `<full SHA>` | `<full SHA>` | <N commits, N files, +A/-D> |

## Conflicts with the base
- `<file>`: <what the base changed> / <what the PR changed>

## Configuration changed by the PR
- `<file>`: loaded by any agent that works in this worktree

## Submodule pointer
- `<path>`: `<old SHA>` -> `<new SHA>`. <State of the new commit>
- Commits it adds: <list, or "not available locally">
- Commits it drops: <list>

## PR description (written by the author, not checked)
<title and description, copied as they are>
```

## validation.md

```markdown
# Validation: <KEY>, round <N>

Checked by reading the code at `<head SHA>`. <What was run, or "Nothing was run".>

## Verdicts
| Target | Protocol | Report | Final |
|---|---|---|---|

## What blocks the merge
- <confirmed blocking findings, conflicts with the base; or "Nothing">

## Findings
| Id | Severity | Result | Origin | In the message |
|---|---|---|---|---|
| <id> | <as in the report> | confirmed / dismissed / not verified | introduced / activated / worsened / already existed | yes / no |

### <id>: <what fails, in one line>
- **Confirmed in the code?** <result, with `file:line`>
- **Introduced by this PR?** <origin, and what the base did>
- **When does it happen?** <what triggers it and what has to coincide>
- **Alternatives:** <ways to fix it, with their cost>
- **In the message:** <yes or no, and why>

## Contradictions
- <id>: <each side> -> <what the user decided, or "open">

## Submodule pointer
- <the line for its state>

## Tests
| Command | Result | Does it exercise the changed code? |
|---|---|---|

## Not verified
- <what, and what it would take to check it>
```

- **Final verdict:** the one in the report, unless the user resolved contradictions. Then apply the
  review skill's own verdict rule again. Without a report verdict, or with `unavailable`, write "no
  verdict".
- **What blocks the merge** comes from the validation, so it can differ from the verdict. A `fail`
  whose only blocking finding was dismissed blocks nothing; say so there.
- **Two protocols on the same target:** split the findings table in three: seen by both, only by the
  first, only by the second. A finding seen by both is one row with its two ids.
- **Two targets:** repeat `Findings` for each one.

## pr-message.md

It is read by the author of the PR, who did not see the review. Do not mention finding ids,
protocols, sessions, the worktree or local paths.

```markdown
<Whether it can be merged and what is missing, in one or two sentences.> Reviewed at `<sha7>`.

**Before merging**
1. `<file:line>`: <what happens>. <When it happens>. <The code that shows it>. <Suggested fix>.

**Suggestions**
1. `<file:line>`: <the same four parts, shorter>

**Not verified**
- <what the author should test, and the expected result>

**Merge order**
- <the line for the submodule pointer>
```

- **Before merging** starts with the conflict with the base, if there is one: which files, and what
  would be lost by keeping only one side.
- A problem that already existed goes under Suggestions, saying that this PR did not introduce it.
- **Three versions,** only if the user wants to choose: full, brief, and blockers only, in this same
  file, each one ready to paste. Say which one you recommend. Without blockers, offer the first two.
- **Two targets:** one file per repo, each with only its own points and the merge order.

## work/

| File | Content |
|---|---|
| `rN-baseline.txt` | Output of the baseline commands, each one under the command that produced it |
| `rN-prompt-<target>-<suffix>.md` | The prompt exactly as it was sent |
