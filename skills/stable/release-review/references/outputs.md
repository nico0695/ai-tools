# Outputs

Four files with fixed English names, plus `work/`. Each piece of information has exactly one home,
so a correction is made in one place only. Headings and prose go in the output language; the
templates below are in English only for reference.

## Contents

- [Severity labels](#severity-labels)
- [README.md](#readmemd)
- [summary.md](#summarymd)
- [findings.md](#findingsmd)
- [changelog.md](#changelogmd)
- [work/](#work)
- [Corrections and re-runs](#corrections-and-re-runs)

## Severity labels

The keys stay canonical. Documents show the label of the output language.

| Key | en | es | pt |
|---|---|---|---|
| `blocker` | blocker | bloqueante | bloqueante |
| `review` | review | revisar | revisar |
| `info` | info | info | info |

For any other language, translate the labels once and use them the same way in every file of the
run.

## README.md

The run card: what someone needs to resume it.

```markdown
---
status: active            # active | done
created: YYYY-MM-DD
updated: YYYY-MM-DD
target: <ref> @ <sha7>
base: <sha7>
window: <as requested, e.g. "last month" or "since v2.3">
release_ref: <ref> @ <sha7>   # or —
lang: <code>
depth: full | quick
ticket: <optional>
---

# <Release review title — label>

## Summary
<verdict and the points to resolve, in 10 lines at most>

## Scope
- In scope: <integrated branches / squashes, counts>
- Pending merges into <release_ref>: <branches>
- Out of scope: <branches / paths, and why>

## Gate decisions
- <question → answer, or "assumed: …" when non-interactive>

## Next step
<what has to happen next; when nothing remains, set status: done>

## Files
- summary.md · findings.md · changelog.md · work/

## Log
- YYYY-MM-DD: <run, corrections, re-runs>
```

## summary.md

The report people actually read. It has to stand on its own.

```markdown
# <title>

**Verdict:** <one or two sentences: are the merges sound, what blocks delivery>

## To resolve before delivering
| # | Severity | What | Action | Ref |
|---|---|---|---|---|

## Pending merges
- `<branch>`: <how to merge it and why (contains the release, keep its resolutions / expected conflicts)>

## Suggested smoke tests
- <area / platform>: <what to exercise, tied to a finding or a risky change>

## Static checks
| Check | Command | Result |
|---|---|---|

## Assumptions and orchestrator decisions
- <defaults taken, what could not be verified and why>
```

In `quick` runs, add one line under the verdict saying that semantics (L2) was not covered.

## findings.md

```markdown
# Findings

## <blocker label>
<findings in the format of references/lenses.md, or "None.">

## <review label>
…

## <info label>
…

## Verified OK
### L1 · Integration mechanics
<merge table summary: N merges, N clean, N resolved and how; squash → source map; lost-lines result>
### L2 · Semantics and contracts
<hotspots / interactions reviewed, one line each with why they are safe>
### L3 · Hygiene and dependencies
<what was checked and holds up>

## Out of scope
| Type | Area | Finding | Evidence |
|---|---|---|---|
```

`Type` is one of `debt`, `bug`, `refactor` or `improvement`. Put here what is true but is not about
the integration: duplicated logic inside one feature, missing tests, misleading commit messages.

## changelog.md

Short, shareable, and written for someone who did not follow the work.

- **Grouping:** by functional area, not by commit or branch.
- **One line per change:** the user-visible effect first, then `— <ticket or "no ticket"> ·
  <platforms or components>`.
- **Mark contract and behavior changes** with ⚠️, saying who has to adapt: clients, other
  services, backend.
- **Include changes to submodules, CI or build** that others must act on (for example, "existing
  clones need `git submodule sync`").
- **Footnote:** what still has to be merged into `release_ref`.
- **Sources:** the first-parent chain of `target` plus the pending branches. Squash bodies and the
  subjects of the merged branches usually say more than the merge commits themselves.

## work/

Raw script output, so a later run or a doubtful reader can re-check without recomputing:

| File | From |
|---|---|
| `remerge.md` | `remerge_table.py` |
| `squash-sources.md` | `squash_sources.py` |
| `lost-lines.md` | `lost_lines.py` |
| `pending.md` | `pending_preview.py` |
| `checks/<name>.log` | static check output (keep only the tail if it is long) |

Nobody reads this folder unless a finding needs it.

## Corrections and re-runs

- **Corrections:** fix a document in place and add a line to the `README.md` log saying what
  changed and why. If a correction changes the verdict, say so in the chat as well.
- **Re-running the same delivery:** create a subfolder `rN-<sha7>/` with the same four files and
  its own `work/`. Update the parent `README.md` (`updated`, `Next step`, `Log`) to point to the
  latest round.
