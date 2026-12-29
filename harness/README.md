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

A small harness may be created and validated directly in `stable/` (e.g. [`task-ledger`](./stable/task-ledger/README.md), two skills for local task files, and [`dossier`](./stable/dossier/README.md), two skills to keep analyses, reviews and releases outside the repository).

Install stable harnesses with the repo installer (into a project, not into this catalog repo; only `dossier` also for your user):

```bash
./install.sh harness --project ~/app                          # menu: the three preselected
./install.sh harness --project ~/app -y                       # sdd-lite only
./install.sh harness --project ~/app --items task-ledger -y   # task-ledger only (--all for the three)
./install.sh harness --project ~/app --items dossier -y       # dossier only
./install.sh harness --user                                   # dossier for all your projects
```

`sdd-lite`: copies `stable/sdd-lite` to `~/app/sdd-lite/` and the `sddl-init` skill into the chosen agent; then run `sddl-init` in the agent to bootstrap the project. `task-ledger`: copies only its `tl-task` and `tl-impact` skills into the chosen agent; then ask the agent to run `tl-task init`. `dossier`: copies only its `dossier` and `dossier-search` skills into the chosen agent, in the project or in your user folder; then ask the agent to run `dossier init` in each clone. Other harnesses are still copied by hand (`bp-init` and equivalents).
