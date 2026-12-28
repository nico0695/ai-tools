# Eval results

One row per approved configuration. **Passed** counts cases with at least 2 of 3 passing attempts and no critical
failure. **Unstable** counts those that passed without all their attempts. **Control** is the same cases against
the previous package, one attempt: a case that also passes there does not measure what the newer package adds.

| Date | Package | Config | Model | Passed | Unstable | Control | Notes |
|---|---|---|---|---|---|---|---|
| 2026-12-27 | 0.6 | claude-sonnet-medium | claude-sonnet-5-6 | 4/4 | 0 | 1/4 | — |
| 2026-12-27 | 0.6 | codex-terra-medium | gpt-6.1-terra | 4/4 | 0 | 2/4 | — |
