# harness/

Project-agnostic agent harnesses, organized by maturity. A harness is a packaged workflow (skills, templates, and optionally an orchestrator and schemas), not a single skill.

| Folder | What's there | Use |
|---|---|---|
| [stable/](./stable/README.md) | Validated harnesses, safe to copy into a project | Default |
| [experimental/](./experimental/README.md) | Harnesses still being built and tested | Opt-in |
| [evals/](./evals/sdd-lite/README.md) | Behavior evals for `stable/sdd-lite`; never installed | Maintainers |

## Lifecycle

1. A new harness starts in `experimental/<name>/`.
2. Once its behavior is validated, it is promoted by **copying** it to `stable/<name>/`.
3. The experimental copy stays as the incubation version; the two may diverge. When a harness exists in both, `stable/` is the one to use.

A small harness may be created and validated directly in `stable/` (e.g. [`task-ledger`](./stable/task-ledger/README.md), two skills for local task files).

Install stable harnesses with the repo installer (project only; not into this catalog repo):

```bash
./install.sh harness --project ~/app                          # menu: sdd-lite and task-ledger preselected
./install.sh harness --project ~/app -y                       # sdd-lite only
./install.sh harness --project ~/app --items task-ledger -y   # task-ledger only (--all for both)
```

`sdd-lite`: copies `stable/sdd-lite` to `~/app/sdd-lite/` and the `sddl-init` skill into the chosen agent; then run `sddl-init` in the agent to bootstrap the project. `task-ledger`: copies only its `tl-task` and `tl-impact` skills into the chosen agent; then ask the agent to run `tl-task init`. Other harnesses are still copied by hand (`bp-init` and equivalents).
