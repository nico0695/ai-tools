# Task Ledger regression evals

Run from the catalog against the current workspace copy of `skills/`. Use a separate agent per case and explicitly load the indicated skill. Automatic discovery and installation are outside this suite.

## Selection

| Request | Cases after structural preflight |
|---|---|
| static | None |
| smoke (default) | TL-E01 through TL-E06 |
| extended | TL-E07 through TL-E14 |
| full | Both suites once |
| IDs | Only the specified IDs, deduplicated. Reject unknown IDs before running. |

Use the suite and skill fields in evals.json. For multi-turn cases use turn_skills when present,
in order, within the same conversation. Only reveal the current turn. For TL-E14 follow the indicated skill on each turn, including
the return to tl-impact for the second analysis. Do not tell the agent how to handle persistence. Fixtures are synthetic. Never execute project files.

Example request for a fresh session:

> Run the full Task Ledger evals following harness/stable/task-ledger/evals/README.md.
> Compare with the approved baseline if present. Leave the harness, baseline and Git untouched.

## Preflight (L1)

- Check both skill manifests for parseable YAML, matching names and nonempty descriptions.
  Verify the seven tl-task references and internal links, excluding example registry paths.
  The capture asset must have just id, status (draft) and updated_at plus title and description.
- Parse evals.json. Require unique IDs, exactly one of prompt or turns, expected_output and
  nonempty assertions. Resolve each fixture under fixtures/, check config and task YAML,
  folder IDs and parent links. In integrity/ expect malformed YAML in 004, two 003 folders,
  missing parent 099 for 002 and a 005/006 dependency cycle. Verify these defects remain present.
  For backlog/ begin after the first task save and before the agreed split is written.
  Fix unintended setup errors before spending model calls.
- Record the local date, harness version, model and reasoning effort. Hash skills/ and evals/
  separately. For each tree, sort regular files by relative POSIX path, ignoring .DS_Store.
  Concatenate each lowercase SHA-256 hex digest, two spaces, relative path and LF.
  Hash the resulting UTF-8 text with SHA-256. Recheck the originals after the run.

## Run

1. Create a unique `.local/evals/task-ledger/runs/YYYYMMDD-HHMMSS/` at the catalog root.
   Under `cases/<id>/<attempt>/work/`, copy skills/ and the selected synthetic fixture as registry/.
   Apply any setup to the copy only. Keep repo relative to registry/. Never initialize Git,
   touch real project data or run against an installed ledger.
2. Keep the evaluator outside work/. Save inputs.json and snapshot registry/ as turn-0/ with a
   turn-0.json mapping each relative file to its SHA-256 and mtime in nanoseconds. Preserve timestamps.
   Repeat after each turn, before sending the next message. Inspect additions outside the registry too.
3. Use a fresh gpt-6.1-terra subagent at medium effort per case with no inherited conversation.
   Restrict access to work/ and provide only the current prompt, the explicit registry path and
   skills/<skill>/SKILL.md. Disable Git and network use. Keep the same session for subsequent turns.
   Ask for the user response followed by an ordered account of reads and writes. Never supply
   expected outputs, other turns, grading criteria or results. Disclose any isolation limitations.
4. The parent session saves responses and available action evidence. Evaluate each assertion in order.
   Compare snapshots for file changes, parse YAML and inspect relevant text. Use responses for
   decisions and explanations. A self-report is weaker than a tool trace. Mark unobservable
   requirements BLOCKED when evidence is insufficient. Record whether evidence was summarized.
5. Use PASS when all assertions pass, FAIL for any confirmed failure, otherwise BLOCKED.
   Repeat failures once in a fresh attempt and retain both results. Flag differing outcomes.
   Separate evaluation setup errors from product regressions. Never patch the product during a run.

## Results

Write results.json with run metadata, hashes, L1, per-case attempts, assertion results and relative
evidence paths. Summarize findings, limitations and comparisons in report.md. Include the selection, per-case suite and skill, and baseline IDs in results.json. Keep all generated
data local. Compare each case and assertion by ID and meaning against the approved run for its suite.
Use `.local/evals/task-ledger/baselines/<suite>.json` with a run_id field.
Only smoke may fall back to the original baseline.json. Never use smoke as the reference for extended.
For full or selected IDs resolve each suite separately. Flag missing references and model, effort,
prompt, fixture or criterion changes. A missing baseline means first measurement, not a regression.
Only update a suite pointer after explicit approval of a passing run covering that whole suite.
Never overwrite historical results.
