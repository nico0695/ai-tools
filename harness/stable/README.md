# stable/

Validated harnesses, ready to copy into a project: copies promoted from `experimental/`, or harnesses created and validated directly here (`task-ledger`).

When a harness exists in both stages, this is the one to use. The experimental copy may keep moving.

## Harnesses

| Harness | What it does | Start here |
|---|---|---|
| `sdd-lite` | Structured workflow for bounded repo changes: bootstrap, proposal, spec, design, plan, one execution stage at a time, QA, optional review/delivery/archive | [USER-GUIDE.md](./sdd-lite/USER-GUIDE.md) |
| `task-ledger` | Local task files for bugs, features, tasks, and ideas: capture, formalize, resume, close; optional read-only impact analysis | [USER-GUIDE.md](./task-ledger/USER-GUIDE.md) |

## Install in a project

```bash
./install.sh harness --project /path/to/your-project                          # menu: both preselected
./install.sh harness --project /path/to/your-project -y                       # sdd-lite only
./install.sh harness --project /path/to/your-project --items task-ledger -y   # task-ledger only
./install.sh harness --project /path/to/your-project --all -y                 # both
```

- `sdd-lite`: the installer copies `stable/sdd-lite` to `./sdd-lite/` in the target project (updates keep `project-context.md`, `skill-catalog.md`, and `openspec/`) and copies `sddl-init` into the chosen agent. Then run `sddl-init` in the agent. Runtime artifacts stay under `./sdd-lite/` in the target project, not in this repository.
- `task-ledger`: the installer copies only the `tl-task` and `tl-impact` skills into the chosen agent (`.claude/skills/`, `.agents/skills/`); the package is not copied. Then ask the agent to run `tl-task init`. The registry (`.local/task-ledger/`) is created by the skill and never touched by the installer. Manual copy: see its [USER-GUIDE.md](./task-ledger/USER-GUIDE.md#install).
