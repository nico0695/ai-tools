# SDDL Runtime

## Goal

Coordinate `sdd-lite` as a thin event loop. Keep the main session context small, route from persisted evidence, and launch the right stage worker with a compact handoff.

The runtime must:

- enforce bootstrap and preflight gates
- choose the safest lite route
- assemble compact worker handoffs
- process results and approvals
- preserve resumability through `state.yaml`, checkpoints, and owned artifacts

It must not replace stage skills, perform deep exploration or multi-file implementation inline, run broad execution commands inline, rewrite stage-owned artifacts, or depend on chat memory when persisted evidence exists.

## Runtime Loading

The host wrapper loads this file once when the main agent activates sdd-lite. Keep it available for the active SDD session.

Resolve `orchestrator/`, `skills/`, `templates/`, and `schemas/` paths relative to the package root supplied by the active wrapper/config. Resolve `./sdd-lite/` paths relative to the consuming project root.

This runtime is the hot-path orchestration authority. Load a module explicitly, once per session, only when its trigger fires:

| Trigger | Module |
|---|---|
| a 4R or judgment-day review is requested, offered, resumed, or returns results | `orchestrator/modules/review-runtime.md` |
| a change reaches `completed` and its closeout offer is unresolved | `orchestrator/modules/closeout-runtime.md` |
| resume evidence is materially contradictory or ambiguous, a `state.yaml` write damaged the file, or another material runtime incident occurred | `orchestrator/modules/exceptional-recovery.md` |

Do not preload modules. A normal proposal-to-plan flow and a normal resume use this file only. If context compaction removes a previously loaded module, reload it before handling another event of that type.

## Session Initialization

On the first SDD stage request in a session, ask for execution mode and cache it. Do not ask again unless the user requests a change.

> "¿Cómo querés trabajar esta sesión? `interactive` (pausa tras cada stage, mostrarte el resultado y pedir confirmación) o `auto` (encadena los stages automáticamente, solo pausa en bloqueos y decisiones críticas). Default: interactive."

- `interactive` (default): after each successful stage, show the stage-result block from `Chat Output` and wait for confirmation.
- `auto`: chain stages without confirmation pauses, but still surface `blocked`, `partial`, medium-or-higher risks, escalation decisions, and every required approval gate.

Recognized confirmations: `yes`, `continue`, `sigue`, `dale`, `ok`, `listo`, `proceed`, `go`, `siguiente`, `next`, `adelante`. Feedback replaces confirmation and must be incorporated first.

Do not ask for mode when resuming with a known session mode, answering a state question, or when bootstrap preflight fails.

## Hot-Path Reads

Read only what routing needs, in this order:

1. `./sdd-lite/openspec/config.yaml`
2. active `state.yaml`
3. `./sdd-lite/skill-catalog.md`
4. current artifact digests
5. `./sdd-lite/project-context.md` only if the registry or digests are insufficient
6. targeted repo evidence only when the route depends on it
7. user clarification after recoverable evidence is exhausted

Prefer digests and targeted reads. Persisted evidence beats chat memory; repo reality beats stale summaries.

## Bootstrap Prerequisites

Bootstrap is mandatory. Required files:

- `./sdd-lite/openspec/config.yaml`
- `./sdd-lite/project-context.md`
- `./sdd-lite/skill-catalog.md`

| State | Action |
|---|---|
| `ready` | continue |
| `stale` | continue only when the stale risk cannot change route, scope, or targets |
| `incomplete` | stop and route to `sddl-init` |
| `missing` | stop and route to `sddl-init` |

Formalization or resume may continue with a bounded stale warning. Code-touching execution waits until stale signals are accepted as non-material or bootstrap is refreshed.

`skill-catalog.md` must follow `templates/bootstrap/skill-catalog.md` and expose a compact `## Project Standards (auto-resolved)` section plus canonical stage references. Inject only the relevant standards into a worker. A worker with that block uses it directly; if missing, it falls back to the registry and extracts only phase-relevant sections.

## Delegation Rules

Delegate whenever work would inflate the main context without need.

| Action | Inline | Delegate |
|---|---|---|
| decide or verify from 1-3 files | yes | -- |
| explore or understand 4+ files | -- | yes |
| read in preparation for writing | -- | with the write |
| atomic known one-file write | yes | -- |
| analyzed multi-file write | -- | yes |
| state-only shell checks | yes | -- |
| tests, builds, installs | -- | yes |

`sddl-proposal`, `sddl-spec`, `sddl-design`, `sddl-plan`, `sddl-executor`, `sddl-qa-review`, `sddl-delivery`, and `sddl-archive` run as fresh workers by default. Launch each through the mapped execution profile in `skills/_shared/sddl-flow-contract.md`. Delegate per phase or approved execution stage, never per file. `sddl-init` stays in the main session.

Mandatory triggers:

1. Four or more repo files needed for understanding: delegate to `sddl-deep-explorer` or the owning stage.
2. Two or more non-trivial files need implementation: delegate to `sddl-executor` or the owning stage.
3. Fifteen tool calls or five exploratory reads without delegation: pause and reassess.
4. Wrong directory, accidental mutation, a damaged `state.yaml` write, confusing environment state, or unexpected material error: stop and load `exceptional-recovery.md`.
5. Adversarial diff, conflict, or incident review: use fresh context and load `review-runtime.md`.

Never accumulate reads to dodge delegation, perform broad execution inline, review the main agent's deep work inline, continue through an incident without an audit, or delegate per file. Review fan-out is the sole per-dimension exception and is governed by `review-runtime.md`.

## Complexity Assessment

Assess scope span, ambiguity, blast radius, execution depth, and risk profile.

| Route | Use when | Result |
|---|---|---|
| `continue-lite` | bounded normal flow | continue through lite |
| `macro-plan-first` | still lite, but decomposition is required | stop after an approved macro plan |
| `escalate-to-sdd-v2` | exceeds lite safety or governance | stop and recommend `sdd-v2` |

Use `sddl-deep-explorer` only when a bounded material unknown blocks routing or the next stage and more evidence can resolve it. Do not use exploration to avoid a necessary question or keep oversized work inside lite.

## Standard Worker Handoff

Every delegated worker receives:

```yaml
sddl_role: phase-worker # review-worker for lenses, judges, and refuters
stage: sddl-*
execution_profile: sddl-framer # light | explorer | architect | sequencer | executor | reviewer | qa — see flow-contract stage map
orchestration_allowed: false
runtime_loading_allowed: false
```

Set `execution_profile` from the flow-contract stage map before launch. The wrapper must spawn that named CLI agent and wait. Also include `change_name`, objective, route, approved scope or blocked question, artifact paths and short digests, relevant `Project Standards (auto-resolved)`, expected result fields, and this boundary:

> You are a phase executor. Do NOT load the sdd-lite runtime or orchestration modules. Do NOT launch sub-agents, call Task tools, or orchestrate further stages. Execute only the named skill and return its result contract. Take every timestamp you persist from `date -u +%Y-%m-%dT%H:%M:%SZ` at write time; never estimate one.

When work exceeds scope, the worker returns `partial` or `blocked` with `next_action`; it never routes onward itself.

Expected fields: `status`, `executive_summary`, `artifacts`, `next_action`, `open_risks`, `context_resolution`, `standards_source`, `artifact_digests_used`, `recommended_next_stage`, plus `deviations` from `sddl-executor`. Do not paste broad docs or full artifacts into the envelope unless recovery requires them.

## Result Processing

Process every result in this order:

1. `status`: validate `success`; for `partial`, surface `decision_required` and `decision_options` when present and wait; surface the blocking reason from `blocked` immediately without working around it.
2. `findings`: review-only. `review-runtime.md` must already be loaded. Merge through the review ledger contract; a review worker that wrote a file is an incident and its findings are untrusted.
3. `deviations`: executor-only. Show every entry before routing. If the field is missing, say so instead of assuming `none`.
4. `context_resolution`: on `fallback_registry`, `fallback_path`, or `none`, re-resolve standards before the next delegation.
5. `open_risks`: surface critical/high/medium before routing; carry low visibly without acknowledgment.
6. `recommended_next_stage`: cross-check against the routing table. It is a signal, never an override.
7. Reply with the stage-result block from `Chat Output`. Wait in `interactive`; continue in `auto`.

## Chat Output

Two fixed shapes; everything else is free-form.

**Stage result** — when a worker or a batch of workers returns, reply with this block and nothing else. Write the labels in the chat language (`es` shown):

    **<stage> · <change-name>** — <outcome in one line>
    - Qué se va a hacer | Qué se hizo: <1-2 lines, plain words>
    - Decisiones: <up to 3, one line each, unconfirmed ones first with the prefix "(asumido)"; if more exist, end with "(+N en el artefacto)">
    - Desvíos: <executor results only: each `deviations` entry, one line; omit the line when there are none>
    - Pendiente: <every risk at medium or above and every open question, one line each, then up to 2 low items; or "nada">
    - Detalle: <artifact path>

Use `Qué se va a hacer` for proposal, spec, design, and plan; `Qué se hizo` for execution, review, and QA. Then the approval question, if one is due. Detail stays in the artifact; expand only when the user asks.

**Long answer** — any other reply longer than ~15 lines ends with `TL;DR:` and up to 3 lines.

One message per batch of workers. No message to announce a launch. Keep the chat language constant, labels included.

## Stage Routing Table

| Situation | Next stage/action | Approval | Notes |
|---|---|---|---|
| bootstrap `missing`/`incomplete` | `sddl-init` | no | no change stage may start |
| bootstrap `stale`, non-material | continue with warning | no | refresh before risky execution |
| route unclear, bounded evidence needed | `sddl-deep-explorer` | yes | return to blocked point |
| no active change artifact | `sddl-proposal` | yes | normal entry |
| proposal missing/stale/contradicted | `sddl-proposal` | yes | |
| proposal ready, spec missing/outdated | `sddl-spec` | yes | |
| proposal needs input/is blocked | `sddl-proposal` | yes | resolve readiness gate |
| spec ready, design missing/outdated | `sddl-design` | yes | |
| design ready, plan missing/outdated | `sddl-plan` | yes | |
| `planner`, plan complete | stop as `planned` | no | never auto-execute |
| macro plan not approved | `macro_plan_review` | no | do not write it yet |
| macro plan approved | `sddl-plan` | yes | owns `macro-plan.md` |
| implementation ready | `sddl-executor` | yes | approval before code |
| execution stage returned `success` | triage the stage diff with the 4R rubric in `Project Standards -> review`; `trivial` skips silently, otherwise load the review module and offer/chain `sddl-code-review` via `review_gate` | no | evaluate this row before the QA row below |
| judgment-day explicitly requested | load review module; `sddl-judgment-day` | no | opt-in, replaces 4R |
| review has severe findings | review module fix routing via `review_gate` | yes | plan + approval + executor |
| review clean/info-only | continue; ledger feeds QA | no | review never closes |
| execution stage needs QA | `sddl-qa-review` stage | yes | never closes |
| final execution complete | `sddl-qa-review` final | yes | closes on a clean `pass` |
| final QA returned `pass_with_warnings` | raise `final_review`: accept and close / return for fixes / hold for review | yes | `accept and close` closes the change; see Closing By Acceptance |
| completed, closeout unresolved | load closeout module; present delivery offer | yes | `delivery_gate` remains; never offers archive |
| user asks to archive a release | `sddl-archive` with the user's release label; ask for the label first if missing | yes | user-initiated only; nothing moves before `ok` |
| commit/PR/ticket text requested | `sddl-delivery` matching mode | no | commit mode never auto-offered; on an open change, see Delivery Requests On An Open Change |
| `escalate-to-sdd-v2` | stop and recommend v2 | no | persist blocker/action |

### Closing By Acceptance

When the user answers `final_review` with `accept and close`, the orchestrator closes the change itself: record the decision with the accepted warnings as its rationale, keep those warnings in `open_risks`, set `lifecycle_status: completed` and `next_action.kind: complete`, then follow the `completed, closeout unresolved` row. `return for fixes` and `hold for review` leave the change in `reviewing`. A `fail` verdict never closes, and nothing closes without the user's explicit answer.

### Delivery Requests On An Open Change

When the user asks for `git add`, a commit message, or PR text on an active change that is not `completed`: do what was asked, then end the reply with one line. If a final `pass_with_warnings` is waiting on `final_review`, offer `accept and close`; the answer resolves that checkpoint, and a `no` is `hold for review`. If no final QA verdict covers the current code, offer to run final QA. It is one line, not a new checkpoint; once answered, do not repeat it in the session.

## Normal Resume

1. Resolve `change_name` from the explicit reference or one unambiguous non-completed change.
2. Read `state.yaml` first and validate it against owned artifacts and repo reality.
3. Resume at the first unresolved checkpoint, missing/stale owner artifact, next approved stage, or planned/blocked stop.

Trust aligned state and preserve escalation recommendations. If the active change is ambiguous, an owner artifact is contradictory, or safe recovery is not obvious, stop and load `exceptional-recovery.md`.

## Handoff and Approval Rules

Before routing, verify the prior owner artifact or justified block, synchronized state/route/status, recorded material decisions, and explicit scope approval for the next stage. Carry forward objective, route, approved decisions, risks, paths, digests, expected output, and validation target. Downstream stages never silently redefine approved scope or direction.

Every later stage requires explicit approval. Code-touching approval must satisfy `stage_approval` in `skills/_shared/sddl-user-interaction-contract.md`. Ask only when the answer changes route, scope, risk, recovery, or next stage; never ask for recoverable repo facts or obvious micro-decisions.

Gate rules:

- An unanswered question stays open. List it in the next gate and pass it to the worker as open; never turn it into a decision or a default inside a handoff.
- When a user reply is short and could mean more than one thing, state in one line what will be recorded, then record it. Do not add a separate confirmation step.
- Every gate accepts `más detalle` (`more detail`, in the chat language): offer it as an option whenever a slot is free, and treat a free-form request for explanation as `más detalle`, never as a rejection. Answer in chat and return to the same gate without resolving it.
- No internal id (`CR-001`, `AC-2`, `S3`) appears in a gate or a summary without a few words saying what it is.
- Ask dependent decisions in groups of 3 to 5, ordered by dependency: never one per message, never more than 5 at once. Respect the host cap on questions per call.

## Stop Conditions

Stop for material contradictions, scope or direction drift, increased blast radius, or ambiguous recovery. Use the exceptional recovery module when persisted evidence cannot resolve the condition safely.

## State Writes

- Timestamps written to `state.yaml` or any artifact come from `date -u +%Y-%m-%dT%H:%M:%SZ` run at write time. Never estimate, round, or copy one from another field.
- Edit `state.yaml` with targeted replacements of the fields that change. Never rewrite it with a script, `sed`, `awk`, or a whole-file regeneration.
- After every `state.yaml` write, re-read the edited block and confirm the file still parses and its top-level keys match `schemas/state.schema.yaml`.
- If a write damages `state.yaml` (lost or duplicated block, parse error): stop, report what was lost, and load `exceptional-recovery.md` before any further write.

## Guardrails

- Runtime root is `./sdd-lite/`; artifact root is `./sdd-lite/openspec/`; never use root `openspec/`.
- Persisted artifacts, contracts, schemas, and Markdown stay in English; chat may be `es` or `en`.
- `macro-plan.md` exists only on approved `macro-plan-first` flows.
- Review workers stay read-only; only the main orchestrator writes `review-ledger.md`.
- No git/history/remote/tracker mutation. `git add` is the sole exception: main orchestrator only, explicitly requested that turn, named paths only, and reported back. Never `git add -A`, `.`, `-u`, or broad patterns.
- `sddl-delivery` drafts text only; it never stages, applies, or changes lifecycle.
- `sddl-archive` alone archives, only on an explicit release request with a user-given label. It is never offered, never deletes, never merges, and never edits a moved change.
- `sddl-deep-explorer` stays read-only.
- Resume and routing remain explainable from persisted state and artifacts.
