# Task contract

The single source of truth for what a task folder contains and when a task may change state. Registry
location, `config.yaml`, and `init` are described in `registry.md`; search and duplicates in `search.md`.

## Task folder

```text
tasks/<id>-<slug>/
  task.md      # the only required file
  history.md   # only when a material change would otherwise lose information
  impact.md    # only when the user asked to keep a tl-impact analysis
  drafts/      # only when the user asked to keep a draft (e.g. an export text)
```

- **`id`:** `TL-` plus a sequential number of at least 3 digits (`TL-001`, `TL-042`, `TL-1000`). The next ID
  is the highest number among all folders in `tasks/` (valid or not) plus one. IDs are never reused. Check that
  the ID does not exist right before creating the folder: several worktrees share one registry.
- **`slug`:** kebab-case ASCII derived from the title at creation, at most 40 characters. It never changes,
  even if the title does.
- ID and path stay the same through closure and reopening. No index file exists: lists and inverse links are
  derived by reading the task files.

## `task.md` frontmatter

| Key | Required | Values |
|---|---|---|
| `id` | yes | `TL-NNN`; must match the folder prefix |
| `type` | no | `bug` · `feature` · `task` · `idea` |
| `status` | yes | `draft` · `ready` · `closed` |
| `severity` | no | `low` · `medium` · `high` |
| `complexity` | no | `low` · `medium` · `high` |
| `updated_at` | yes | local date `YYYY-MM-DD` |
| `duplicate_of` | no | one task ID |
| `related` | no | list of task IDs |
| `blocked_by` | no | list of task IDs |
| `refs` | no | list of `{kind, target, label?}` |
| `validated_commit` | no | exact commit SHA |

- Omit an optional key when it has no value. `type`, `severity`, and `complexity` have no default.
- No other keys are defined (no `priority`, no tracker fields); never add one. Unknown keys found in an existing
  file are preserved untouched when editing.

Example (a bug ready to fix, with references and a validated commit):

```yaml
---
id: TL-007
type: bug
status: ready
severity: high
complexity: low
updated_at: 2026-12-08
duplicate_of: TL-003
related: [TL-002]
refs:
  - kind: tracker
    target: https://tracker.example.com/browse/APP-123
  - kind: impact
    target: impact.md
    label: login flow analysis
validated_commit: 3f9c2ab1e4d5
---
```

## Body

```markdown
# <title>

<short description>

## Objective
## Acceptance
## Open questions
## Decisions
## Validation
## Closure
```

- Only the title and the short description are required. Add a `##` section only when it has content; never
  write an empty or placeholder section. Use exactly these headings, in this order.
- The body holds the current text, not a log. Decisions keep the decision and its reason, not the
  conversation.
- Headings and keys are in English; free text stays in the language the user gave it.
- Never invent data to fill the contract.

## Capture

A new task has `id`, `status: draft`, `updated_at`, a title, and a short description (`assets/task.md`).
Add `type` only if it is already known; otherwise omit the key. An incomplete report may be saved as is.

## States

- **`draft`:** newly captured, missing information, or waiting on a decision. Record a relevant question under
  `## Open questions` instead of using another state.
- **`ready`:** meets the rules below. `ready` does not mean validated nor necessarily unblocked.
- **`closed`:** no longer active (see Closure). It does not mean every check passed.
- `blocked_by` expresses an execution dependency. It never changes the state by itself and never stands in
  for a missing decision.

### `ready` rules

All types need: `type` set, a concrete objective, an observable way to check it, and limits when they change
acceptance. Do not repeat the expected result as a separate criterion if it already works as one. A pending
decision that changes business behavior, scope, material constraints, or acceptance blocks `ready` until the
user answers. `severity` and `complexity` are never required.

| Type | Additionally needs |
|---|---|
| `bug` (to fix) | observed behavior, expected behavior, how to verify. Environment, version, or reproduction only when they distinguish the case or make it checkable. Root cause is not required |
| `bug` (to investigate) | what to find out and what to deliver |
| `feature` | capability or outcome, affected user or flow, observable acceptance |
| `task` | technical or operational deliverable, reason, verification; behavior to preserve when it is an acceptance criterion |
| `idea` | opportunity and value if known; to be ready as exploration, a concrete question and the evidence that would decide it. It commits to no implementation |

- A bug's `## Objective` says whether it is to **investigate** or to **fix**; there is no separate field. When
  an investigated bug moves to fixing, update objective and acceptance and re-evaluate `ready`; it does not
  carry over automatically.
- A requirement is either a `feature` or an acceptance condition of another task; there is no `requirement`
  type.
- An `idea` that is decided for implementation links to its task with `related`.

## `updated_at`

Set to the local date on creation and on every material change to content, status, relations, references, or
evidence. Reading, searching, or listing never changes it.

## Relations

- Only task IDs: `duplicate_of` (scalar), `related` (list), `blocked_by` (list). Never paths or URLs.
- Stored only on the declaring side; inverses are derived when listing or showing. Never write inverse links.
- `duplicate_of` links a secondary task to the main one without closing it.
- `related` is context; `blocked_by` is a real dependency.
- Relations and `refs` are never mixed.

## `refs`

- Optional. Each entry: `kind` (free, descriptive), `target` (path or URL to the original), `label` (optional).
- No `kind` triggers behavior. Examples: `tracker` (exported item), `impact` (saved analysis), `doc`.
- Relative paths resolve from the folder that contains `task.md`, not from the working directory nor the repo
  root: `target: impact.md` is the file next to the task. URLs are used as given.
- Point to originals; never copy their content, keep a separate references file, or store diffs.

## Validation

- Optional `## Validation` section: what was checked and the observed result; when useful, method, version,
  source, and limits. It may be one line, a link to existing proof with the relevant result, or a longer block.
- A planned test, a PR, or a generic green check does not prove a criterion.
- `validated_commit` is the exact commit of the last check actually tied to a commit, even if it failed. Never
  default to `HEAD` and never infer it.
- When the criteria or the relevant code change, the previous validation stays as background and no longer
  proves the current objective.

## Closure

- Close only on the user's explicit request. Neither a PR nor evidence is required.
- If a material check is pending and the user has not accepted it, warn and confirm before closing. Mentioning
  it is not accepting it; only an explicit "close with it pending" is.
- Write a short reason in `## Closure` when closing as duplicate, as discarded, or with material checks
  pending. A plain close does not create `history.md`.
- Closing records existing results and links when they add value. It never runs tests or reviews, opens or
  merges PRs, or changes an external tracker.

## Reopen

- Same folder, ID, and history.
- Move the previous `## Closure` to `history.md`.
- Back to `ready` only if objective and acceptance are still valid and the `ready` rules are met; otherwise
  `draft` (missing context or a decision to confirm).
- The previous validation is background and does not prove the reopened case: mark the existing
  `## Validation` as prior to the reopen (with date) and keep `validated_commit` as is.

## `history.md`

Created only when a material change would lose information in `task.md`:

- reopening (the previous `## Closure` moves here)
- change of objective or acceptance (e.g. investigate → fix)
- a reverted decision
- consolidation of a confirmed duplicate

One line per entry, oldest first. `<change>` and `<reason>` are free text in the user's language; only YAML
keys and section headings are in English:

```markdown
- YYYY-MM-DD — <change> — <reason>
```

Never one entry per edit and never copies of earlier versions.

## `impact.md` and `drafts/`

- `impact.md` exists only when the user asks to keep a `tl-impact` analysis. Saving it is an update: write the
  analysis as presented (format in `tl-impact/SKILL.md` §Step 4, without its closing save hint), add a `refs`
  entry `{kind: impact, target: impact.md}` if not already present, update `updated_at`, and confirm first,
  also before replacing an existing one.
- `drafts/` exists only when the user asks to keep a draft, such as an export text.

## `severity` and `complexity`

- Independent; omit when they add nothing or there is no basis to estimate them.
- `severity`: impact of the problem, mainly for bugs (who is affected, what it prevents, whether data is at
  risk).
- `complexity`: estimated difficulty of the defined work, not hours. May be revised. For an investigation it
  measures investigating, not the eventual fix.
- No automatic mapping to tracker fields.
