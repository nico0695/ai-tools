# release-review — usage

Checks that a release, or any set of merges, came together cleanly before you deliver it. It looks
for work lost or duplicated by merges and squashes, behavior or contract changes nobody announced,
branches that never made it in, and test leftovers. It leaves a verdict, the points to resolve and a
changelog. It reads git and never writes to it.

## When to use it

- A release was assembled from several branches (merges, squashes, release syncs), and you want to
  know nothing was dropped or doubled along the way before shipping it.
- An integration branch carries merges that still have to reach the release branch, and you want
  to know how to merge them without redoing conflict resolutions.
- You want one changelog of everything that entered in a window, with the changes that others have
  to adapt to flagged.

## When not to

- You want one diff, commit or PR reviewed for defects. That is a code-review skill's job; this
  one reviews how changes were combined, not their design.
- You are in the middle of a merge and want a conflict resolved. Nothing here merges or edits.
- You only want a commit message or PR text. It does not draft those.

## How to invoke

Explicit invocation, or a request to review the merges of a release or a window, or to validate a
release or integration branch before delivering it ("review the merges of the last month",
"validar la release"). It suggests itself once, without starting, when you are preparing a delivery
from several merged branches and have not asked for it. A full run launches three reviewers, so it
never starts on its own.

Plain words are enough. Name the window ("last month", "since v2.3", `abc123..def456`) and,
optionally, the branch to deliver; everything else is inferred. Say `quick` for a mechanical-only
pass without reviewers, or `lang=es` to force the language of the documents.

## What you'll be asked

One gate, once, with what was resolved and only the questions it could not answer:

```
Target: release-candidate/2.4 @ 4f2a9c1   Window: since 2025-03-01 → base 8e01b7d
Release ref: release/2.4 @ 77c0d12   Pending into it: feature/payments, fix/cache-ttl
Inventory: 12 merges · 9 squashes · 31 branches active (22 integrated, 5 other line, 4 to classify)
Checks: npm test · npm run lint · npm run typecheck   (run? yes / no)
Output: .local/reviews/zz-merge-2025-03-31-release-2.4/ · language: en
Decide: spike/new-router, wip/i18n — out of scope?   squash 3d9e… differs from its branch — intended?
```

If the last `git fetch` is older than a day, it asks you to run it first.

## What you get

A folder with four files and the raw script output:

| File | For |
|---|---|
| `summary.md` | the verdict, what to resolve before delivering, how to do the pending merges, smoke tests, check results |
| `findings.md` | every finding, verified, with evidence; what was checked and holds up; what is out of scope |
| `changelog.md` | what entered, by area, with contract and behavior changes flagged |
| `README.md` | the run card: resolved scope, gate decisions, next step, log |
| `work/` | merge table, squash → source map, lost lines, pending-merge preview |

## Minimal example

> "Review the merges that went into release/2.4 this month before we ship"

In chat, at the end:

```
Verdict: merges are sound — nothing lost or duplicated; checks pass. 2 points to resolve before shipping.
1. review · `orderPaid` is no longer emitted (a3c91e0, "refactor checkout events"); the mobile client
   still listens for it. Confirm the client version that ships with 2.4.
2. review · `vendor/sdk` points at 91be3f2, which is only on a feature branch of the SDK repo.
Pending: merge feature/payments as is — it already contains release/2.4 and its conflict resolutions.
Details: .local/reviews/zz-merge-2025-03-31-release-2.4/summary.md
```

---

For the lenses, the scripts, the verification rule and why it is shaped this way, see
[README.md](./README.md).
