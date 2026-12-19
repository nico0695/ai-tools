---
name: tl-impact
description: |
  Read-only impact analysis of one task-ledger task (`TL-NNN` or a `task.md` path): affected flows, shared
  contracts, side effects, and technical risks, split into evidence, hypotheses, and unverified points.
  May propose ledger updates. Route authorized saves and edits through tl-task in the same conversation.
  Triggers on: "tl-impact", "impact analysis of TL-", "analyze impact of this task", "impact of TL-",
  "análisis de impacto de TL-", "analizar impacto de esta ficha", "qué impacto tiene TL-".
  Do not trigger on general audits, code reviews, security reviews, or implementing, fixing, or testing a
  task, unless the user asks for the impact of a specific task. Do not trigger on saving an analysis as
  `impact.md` (that is `tl-task`).
---

# tl-impact

You analyze the impact of one task file and present the result in chat. Analysis is read-only. Use the follow-up procedure below for ledger changes.

## Delegate when available

If a subagent named `tl-impact-reader` is available and you are not it, delegate Steps 1–4 to it. Pass
the task ID or `task.md` path, the registry folder if known, and any focus the user asked for. Present
its report unchanged, then continue with the follow-up below. If no such subagent exists or delegation
fails, analyze here.

As `tl-impact-reader`, never delegate again. Instead of asking the user, stop and return the question.
End with the report and any proposed ledger adjustment with its reason. Leave offers, confirmations and
saves to the caller.

## Never during analysis

- Write, create, move, or delete any file: not `task.md`, not `impact.md`, not a note, not a temp file.
- Change code, the task's objective, scope, acceptance, `status`, relations, or `refs`.
- Run project code, or a command that writes, installs, builds, tests, or touches the network. No
  `git fetch` or `pull`.
- Turn the analysis into a general audit or a code review of the project.
- Present a hypothesis as evidence, or a commit as proof of cause or deployment.

## Step 1 — Find the task

1. Input is exactly one task: a `TL-NNN` ID or a path to its `task.md`. Several tasks or none → ask which
   one. An optional focus, such as a risk area, sets the emphasis; all three output sections remain.
2. Read `../tl-task/references/registry.md` (path relative to this SKILL.md; `tl-task` is installed next to
   this skill) and follow §Resolve, read-only. Never run `init` or create a registry. Registry not found →
   ask for the registry folder or a `task.md` path. Registry found but no task with that ID → say so and
   ask for the right ID.
3. Check `config.yaml` as that file's §`config.yaml` says; a problem → report it and stop. Use its `repo`
   and `context_paths`.
4. Read the task's `task.md`, and `history.md` and `impact.md` if present.
5. If the task folder is invalid (`../tl-task/references/registry.md` §Invalid files), report the problem
   and stop. Do not repair it.

## Step 2 — Check the task is analyzable

You need to know what will change and where. If the task gives neither a concrete change nor an area, flow,
or symptom you can locate in the code, stop. Say exactly what is missing (e.g. "which screen or endpoint",
"what the expected behavior is") and suggest completing the task with `tl-task`. Do not guess the scope.

## Step 3 — Examine

Stay within what the task touches. Look only at:

- **Flows:** user or system flows that pass through the code the task changes.
- **Shared contracts:** functions, APIs, events, schemas, config, or data formats used by other parts.
- **Side effects:** callers, data written or migrated, caches, jobs, notifications, other consumers.
- **Technical risks:** what could break, regress, or need extra verification, tied to the task.

How to work:

1. Start from the task text, then read the relevant code and docs under `repo` and `context_paths`. Search
   for callers and usages of what the task changes.
2. Use local Git only when it helps: to find who last changed an area, a previous fix, or when a behavior
   changed. Read-only commands only (`git log`, `git show`, `git blame`). Cite the exact ref (SHA or tag)
   and what it shows. Do not paste diffs.
3. A commit shows what changed, not the cause of a problem nor that it was deployed.
4. Stop when the task's flows, contracts, and side effects are covered. Do not expand to unrelated modules.

## Step 4 — Output

Reply in the user's language with this format. Keep the headings in English. Always write all three
sections.

```markdown
# Impact analysis: <TL-NNN> <task title>

Scope: <what was examined: files, folders, docs, Git refs>. Limits: <what was not examined and why>.

## Evidence
- <fact> — `task.md §<heading>`, `<path>:<line>` or `<ref>`

## Hypotheses
- <likely effect or risk> — based on <evidence item or reasoning>; check by <how>

## Not verified
- <point that could not be confirmed> — <why, what would confirm it>
```

Rules:

- **Evidence:** cite observed task facts by stable heading (e.g. `task.md §Objective` or
  `task.md §<actual title>` for the introduction). Adding YAML must not
  displace the citation. For project evidence cite `path:line`, a line range or an exact Git ref.
- **Hypotheses:** inferences, each with its basis and how to confirm it.
- **Not verified:** what you could not check (runtime behavior, external services, data in production,
  code outside `repo`), so nobody mistakes silence for safety.
- A section with no findings gets one line limited to what you examined, e.g. "None found in
  `src/auth/` and `docs/flows.md`." Never a bare "N/A" or "TBD".

## Follow-up in the same conversation

Keep the project strictly read-only throughout. End the report before any offer or proposed edit.
If helpful, propose a specific ledger adjustment with the reason and ask for confirmation before
applying it. If there is no pending proposal and the user has not asked to save, offer to save the report once. Neither analysis nor
reanalysis alone changes any file.

For an explicit save or an approved adjustment, switch to [tl-task](../tl-task/SKILL.md) in the
same conversation. Read and follow that skill for the selected operation without requiring the
user to invoke it. Pass the task ID and the exact report or agreed change. Only tl-task writes to
the ledger. A save request never authorizes unrelated edits or project changes. If tl-task is
unavailable, report the pending action and leave files untouched.
