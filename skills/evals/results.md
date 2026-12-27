# Eval results

One row per approved skill and configuration. **Passed** counts cases with at least 2 of 3 passing
attempts and no critical failure. **Unstable** counts those that passed without all their attempts.
**No skill** is the control: the same behavior cases without the skill, one attempt, scored only on outcome.

| Date | Skill | Config | Model | Passed | Unstable | No skill | Notes |
|---|---|---|---|---|---|---|---|
| 2026-12-21 | standard-code-review | claude-sonnet-medium | claude-sonnet-5-6 | 7/7 | 0 | 5/5 | — |
| 2026-12-21 | standard-code-review | codex-terra-medium | gpt-6.1-terra | 7/7 | 0 | 4/5 | — |
| 2026-12-21 | standard-code-review | opencode-deepseek-flash | opencode-go/deepseek-v4.1-flash | 7/7 | 1 | — | Informative config, no control run |
| 2026-12-26 | commit-closer | claude-sonnet-medium | claude-sonnet-5-6 | 7/7 | 0 | 2/5 | — |
