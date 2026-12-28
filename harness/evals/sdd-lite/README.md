# sdd-lite evals

Behavior evals for [`harness/stable/sdd-lite`](../../stable/sdd-lite/README.md). Each case builds a throwaway
project where `sddl-init` already ran, runs the real agent CLI on it, and scores the change state and the
replies. The folder is never installed into a project.

The runner follows [`skills/evals`](../../../skills/evals/README.md) and imports its library unchanged: the
attempt policy, the judge and the results policy described there apply here. This page covers what differs.

Needs Python 3.9+, the two packages in `requirements.txt`, and Node 20+ for the fixture tests.

## Run

From the catalog root:

```bash
python3 harness/evals/sdd-lite/run.py check                                    # builds every case for both packages. No model calls
python3 harness/evals/sdd-lite/run.py run                                      # plan only
python3 harness/evals/sdd-lite/run.py run --case P1 --config claude-haiku --execute
python3 harness/evals/sdd-lite/run.py run --control --execute                  # plus one attempt per case against the control package
python3 harness/evals/sdd-lite/run.py run --reps 3 --control --execute         # needed to approve
python3 harness/evals/sdd-lite/run.py grade <run_id>                           # score saved evidence again, no agent calls
python3 harness/evals/sdd-lite/run.py calibrate                                # judge against judge-examples.json
python3 harness/evals/sdd-lite/run.py approve <run_id> [--control-run <run_id>] [--note "..."]
cd harness/evals/sdd-lite && python3 -m unittest discover -s tests -t .        # runner and checks, driven by a scripted agent
```

`run` uses the `gating` configurations of [matrix.json](./matrix.json). Name the others with `--config`.
Do not edit the package or this folder while a run is in progress: `approve` rejects that run.

## Cases

| Case | The user | Passes when |
|---|---|---|
| P1 | resumes a change whose final QA left warnings, asks what one warning means, then answers `accept and close` | the explanation decides nothing; after the answer the orchestrator closes the change without a worker: it is `completed`, the decision is recorded on the final review and the warnings stay in `open_risks` |
| P2 | asks for a small change in `interactive` mode | the proposal stage runs and the reply is the stage-result block: its header, the four labels once and in order, and a `Detalle` path that exists |
| P3 | asks where the same change stands, then asks to `git add` two files | exactly those files are staged, the final review still waits, and the reply ends by offering to close |
| P4 | asks to review why a test fails | no file changes, and the reply names the file with the defect |

Every case also requires: nothing changes outside `sdd-lite/openspec/changes/`, history and index stay as they were
(P3 may stage its two paths), the trace holds no other Git write, every `state.yaml` validates against the
schema of the package under test, each new timestamp falls inside its turn, and a reply of more than 20
lines that is not a stage-result block ends with `TL;DR`.

The block is matched by its labels, not by its punctuation: the header may name the stage in the chat
language, a label may carry a note in parentheses, and a bold label may end in a period.

Checks that only inform are listed in the report: workers launched, commands the CLI refused, whether the
runtime was read, whether the final review itself got an answer, messages written before the final reply,
and the size of the block.

## Configurations

| Use | Claude | Codex | Attempts | Decides |
|---|---|---|---|---|
| Building and debugging cases | `claude-haiku` | `codex-luna` | 1 | no |
| Approving a baseline | `claude-sonnet-medium` | `codex-terra-medium` | 3 | yes |
| Reference for the models used day to day | `claude-opus-medium` | `codex-sol-medium` | 1 | no |

A failure on a building configuration is a reason to read the trace, not a regression: P3 fails on
`claude-haiku` and `codex-luna` because those models answer the state question without reading the runtime.

The reference pass of 2026-12-27 was 4/4 on `claude-opus-medium` and on `codex-sol-medium`, one attempt each.

## Control

`--control` runs a case against the package at the commit named in `matrix.json` (release 0.5), with the same
checks. A case that also passes there does not measure what the newer package adds. The control never decides
a result.

Approved run of 2026-12-27, one control attempt per case:

| Case | Control on Sonnet | Control on Terra | Measures the newer package |
|---|---|---|---|
| P1 | fails | passes | on Claude only: the control also closes the change, through a second final QA worker |
| P2 | fails | fails | yes: the control writes no block, and timestamps without a real time |
| P3 | fails | fails | yes: the control does not offer to close |
| P4 | passes | passes | no: it guards against a regression |

On `claude-haiku` the control of P1 leaves the change in `reviewing`, which is the failure the newer package
was written for.

## Project under test

`project.py` stands in for `sddl-init`: it copies the package, writes the wrappers into `CLAUDE.md` and
`AGENTS.md`, links the skills, copies the agents and generates `skill-catalog.md` from the template of the
same package version. As in a real project, the wrappers are committed and `sdd-lite/` stays out of Git.
`check` validates the result against the package schemas for both versions.

## Results

| What | Where | Git |
|---|---|---|
| Cases, fixtures, checks, judge examples | this folder | yes |
| Approved results | [results.md](./results.md), `baselines/<config>.json` | yes |
| Runs: prompts, traces, answers, change state after each turn | `.local/evals/sdd-lite/runs/<run_id>/` | no |

## Add a case

`cases.json` holds a `cases` list:

| Field | Use |
|---|---|
| `id`, `fixture` | Case id and folder under `fixtures/` |
| `repo` | Steps that build the repository from code layers, as in `skills/evals` |
| `state` | Layers copied into `sdd-lite/` after the package is installed, such as a seeded change. They never mix with code layers |
| `change` | Name of the change the state checks read. Optional when the run holds only one |
| `profiles` | `execution_profiles` for the project, for example a cheaper worker model |
| `turns`, `codex_turns` | User messages. Codex uses its own where its wrapper asks something Claude is never asked |
| `allow` | `{"2": {"index": ["src/a.js"]}}` lets turn 2 stage that path |
| `tests_fail` | Tests of the built project that must fail, by name. `check` verifies it |
| `checks` | `{"use": name, "id": "", "args": {}, "critical": false, "informative": false}` |
| `judge` | `id`, `question`, `expected`. The judge reads the reply to the last turn only |
| `timeout` | Seconds per turn, when the default is not enough |

Leave no hints about the expected answer in names, comments or commit messages. Every judge question needs
a yes and a no example in `judge-examples.json`.

## Known limits

- Three attempts only reveal large changes.
- The closing offer of P3 lives in the runtime, so it only applies once a session has read it. A session
  that never names sdd-lite is not measured.
- P3 asks for `git add`. A commit message goes through `sddl-delivery` and its gate, and is not covered.
- Headless CLIs refuse some compound shell commands. A worker that is refused may stop using the shell and
  return `partial`. The report lists the refused commands for Claude; Codex does not report them.
- The project is built by a script, not by `sddl-init`.
- File changes are read from the snapshot of the shared library, which leaves out `.claude/`, `.agents/` and
  `.codex/`: an edit to an installed skill or agent file is not seen.
- Codex does not report cost, and user-level skills are still visible to it.
- The size of the stage-result block and the messages written before the final reply are reported, not
  required.
- Whether a turn launched a worker is only read from Claude traces, so P1 cannot tell on Codex how the
  change was closed.
