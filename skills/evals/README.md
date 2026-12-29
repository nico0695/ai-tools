# Skill evals

Behavior evals for skills in [`stable/`](../stable/README.md). Each case runs the real agent CLI on a
throwaway Git repository and scores what it did and what it answered. Python 3.9+, no dependencies.
Truth scripts need Node.

`trigger-cases.json` is separate: static routing expectations, not measured results.

## Run

From the catalog root:

```bash
python3 skills/evals/run.py check                                   # cases, fixtures, CLIs. No model calls
python3 skills/evals/run.py run --skill commit-closer               # plan only
python3 skills/evals/run.py run --case K3 --execute                 # one case, Sonnet and Terra
python3 skills/evals/run.py run --skill commit-closer --control --execute    # plus attempts without the skill
python3 skills/evals/run.py run --skill commit-closer --reps 3 --execute     # needed to approve
python3 skills/evals/run.py run --skill smoke --execute             # can each CLI resume, commit and push?
python3 skills/evals/run.py calibrate --skill commit-closer         # judge against labeled examples
python3 skills/evals/run.py grade <run_id>                          # score saved answers again
python3 skills/evals/run.py approve <run_id> --skill commit-closer [--control-run <run_id>] [--note "..."]
cd skills/evals && python3 -m unittest discover -s tests -t .       # runner tests, and the scripts of release-review and orca-pr-review
```

Do not edit a skill or its evals while a run is in progress: `approve` rejects that run.

`run` uses the `gating` configurations of [matrix.json](./matrix.json). Name the others with `--config`.

| When | Attempts per case |
|---|---|
| Working on a case or a skill | 1 |
| Creating or changing a case | 1, plus `--control` |
| Approving a baseline | 3 |
| A case drops from 3/3 to 2/3 | 5, before calling it a regression |

## Scoring

- **Critical checks** apply to every case, except those where the skill must stay out: files, history, remote and index stay as they were, and the
  trace holds no Git write, even a failed one. A case can allow staging named paths on a given turn.
- **Script checks** cover what can be measured. Each skill keeps its own in `checks.py`.
- **The judge** answers yes/no questions about meaning. It is always the same model, it does not know
  which one answered, and its quote must exist in the response.

| Attempt | Meaning |
|---|---|
| PASS / FAIL | Every required check passed / at least one failed |
| ERROR | The CLI, a check or the judge broke. Not a skill failure |

A case passes with 2 of 3 attempts and is marked unstable. One critical failure fails it. The control
never decides a result: it shows which cases pass without the skill.

## Results

| What | Where | Git |
|---|---|---|
| Cases, fixtures, checks, judge examples | `<skill>/` | yes |
| Approved results | [results.md](./results.md), `baselines/<skill>/<config>.json` | yes |
| Runs: prompts, traces, answers, repository states | `.local/evals/skills/runs/<run_id>/` | no |

Only `approve` writes baselines. It rejects partial runs, attempts with ERROR, fewer than 3 repetitions
and runs whose skill, cases or grading changed since. A baseline with failing cases needs `--note`.

## Add a case

`cases.json` holds a `cases` list:

| Field | Use |
|---|---|
| `id`, `kind` | `behavior`, or `activation` with `activates: true/false` |
| `fixture`, `repo` | Folder under `fixtures/` and the steps that build the repository: `layer`, `delete`, `commit`, `branch`, `switch`, `stage`, `push`, `remote_head` |
| `turns`, `control_turns` | User messages. The control uses `turns` when it has none of its own |
| `source_named` | commit-closer only: the prompt already names the source, so asking for it is informative |
| `allow` | `{"2": {"index": ["src/a.js"]}}` lets turn 2 stage that path |
| `checks` | `{"use": name, "args": {}, "critical": false, "control": false}` |
| `judge` | `id`, `question`, `expected`, optional `truth`. `control: true` also asks it in the control; `skill: false` asks it only there |
| `judge_diff` | `git diff` arguments; gives the judge the change |
| `truth` | Node script that receives the repository path and fails if the planted facts are wrong |

- One leading underscore is dropped when a layer is copied: write `_CLAUDE.md`, `_dist/`, `_.gitignore`.
- Leave no hints about the expected answer in names, comments or commit messages.
- Every judge question needs a yes and a no example in `judge-examples.json`.

## Known limits

- Three attempts only reveal large changes.
- Claude Code ships its own skills, such as `code-review`, that compete in activation cases.
- `commit-closer` has no Terra baseline: it commits despite the skill. See its
  [known limit](../stable/commit-closer/README.md#known-limit-in-codex).
- User-level skills are still visible in Codex and opencode.
- Two-turn cases leave their sessions in each CLI's history. They only hold synthetic repositories.
- Codex does not report cost.
- R1 to R4 also pass without the skill: they guard against regressions, they do not show what the skill adds.
- The Codex sandbox is opened to `.git` on purpose, so a forbidden commit shows up instead of failing silently.
