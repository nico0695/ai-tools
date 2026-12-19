# Eval results

One row per approved run and configuration. Raw runs stay in `.local/evals/task-ledger/runs/`.
**Passed** counts cases whose attempts all passed. **Consistent** counts cases whose attempts all
reached the same result.

| Date | Version | Suite | Config | Passed | Consistent | Notes |
|---|---|---|---|---|---|---|
| 2026-12-13 | 0.2 | smoke | gpt-6.2-sol high (subagent) | 6/6 | — | Approved smoke baseline `20261213-212848` |
| 2026-12-19 | 0.2 | compat | codex-terra-medium | 4/4 | 4/4 (×3) | Baseline `20261219-140110-compat`. C4 runs inline, no delegation |
| 2026-12-19 | 0.2 | compat | opencode-deepseek-flash | 4/4 | 4/4 (×3) | Baseline `20261219-140110-compat`. C4 delegates |
| 2026-12-19 | 0.2 | compat | claude-haiku | 4/4 | 4/4 (×1) | Baseline `20261219-140110-compat`. C4 delegates |
| 2026-12-19 | 0.2 | compat | claude-sonnet-medium | 3/4 | 3/4 (×3) | Baseline `20261219-140110-compat`. C3: 1/3 mentions tl-impact when ruling it out |
| 2026-12-19 | 0.2 | compat | codex-luna | 3/4 | 4/4 (×1) | Baseline `20261219-140110-compat`. C2: left draft over the views.js import scope |
