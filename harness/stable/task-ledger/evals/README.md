# Task Ledger evals

[Overview](../README.md) · [Regression protocol](./protocol.md) · [Results](./results.md)

Evals live in the catalog only. The installer copies `skills/`, never `evals/` or `agents/`.

## Suites

| Suite | Checks | Runs with | Judged by |
|---|---|---|---|
| Regression: `smoke` TL-E01–E06, `extended` TL-E07–E14 ([evals.json](./evals.json)) | Skill behavior case by case | One subagent per case, driven by an evaluator session | The evaluator, per [protocol.md](./protocol.md) |
| Compat C1–C5 ([compat/cases.json](./compat/cases.json)) | The same skills in Claude Code, Codex and opencode: discovery, `tl-impact` suggestions, delegation to `tl-impact-reader` and which `refs` formalization writes | The real CLIs headless, per [compat/matrix.json](./compat/matrix.json) | Script checks: file hashes, final answer, trace |

Fixtures under `fixtures/` are synthetic and shared by both suites. Never execute project files.

## Where things live

| What | Where | Git |
|---|---|---|
| Cases, fixtures, matrix, runner, protocol | `evals/` | yes |
| Approved results, one row per run and config | [results.md](./results.md) | yes |
| Runs: metadata, traces, file hashes, changed files | `.local/evals/task-ledger/runs/<timestamp>-<suite>/` | no |
| Baseline pointers | `.local/evals/task-ledger/baselines/<suite>.json`, `baselines/compat/<config>.json` | no |

## Run

Regression, from a fresh session:

> Run the smoke Task Ledger evals following harness/stable/task-ledger/evals/protocol.md.
> Compare with the approved baseline if present. Leave the harness, baseline and Git untouched.

Compat, from the catalog root:

```bash
python3 harness/stable/task-ledger/evals/compat/run.py check                    # static checks, CLI versions
python3 harness/stable/task-ledger/evals/compat/run.py run                      # plan only
python3 harness/stable/task-ledger/evals/compat/run.py run --execute --jobs 3   # call the models
python3 harness/stable/task-ledger/evals/compat/run.py run --execute --config claude-sonnet-medium --case C4
```

Each attempt runs in a temporary folder outside the catalog with the skills and the agent's
`tl-impact-reader` template in that agent's folders. Configs marked `gating` decide the exit code.
For the others, and for delegation under Codex, results are informative.

## Results policy

1. Read `report.md` in the run folder: pass counts, consistency across attempts, failures with
   their evidence path, and differences from the baselines.
2. Approve explicitly. For compat:
   `run.py approve <run_id> [--config ID] [--note "..."]` updates the baselines and appends the rows
   to `results.md`. For regression follow [protocol.md](./protocol.md#results).
3. Never copy traces or transcripts into Git: they hold local paths and are large. Quote at most a
   short excerpt in the Notes column when a failure explains a change.

Runs that are not baselines can be deleted at any time.

## Known limits

- Agents still load user-level skills and settings (`~/.claude/skills`, `~/.agents/skills`). Claude runs
  with `--setting-sources project`.
- Codex may ignore project agents in an untrusted folder, and it cannot restrict a subagent to
  read-only. C4 delegation is informative there.
