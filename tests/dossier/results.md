# Dossier validation results

One row per validation that was run. A case that is only written appears under [Pending](#pending).
Conversations and generated files are not versioned.

| Date | Version | Agent | Passed | Notes |
|---|---|---|---|---|
| 2026-12-28 | Stage 1 | `status.mjs`, Node.js 20.18.1, macOS | 66/66 | `node --test tests/dossier/scripts/*.test.mjs` |
| 2026-12-28 | Stage 1 | Claude Code 2.1.358, Sonnet medium, headless | Case 5: A1, A2, B1, B2, C and D. Case 13: 13.1 and 13.3 to 13.12 | One run per case. B1 and B2 ran in Spanish and in English. A3 is partial: see below |
| 2026-12-28 | Stage 1 | Claude Code 2.1.358, Sonnet medium, headless | Design check: writing in the base folder, outside the project | Without authorization it is denied, in the `default` and `acceptEdits` modes. With `--add-dir` or `additionalDirectories` it writes. The README explains how to authorize it |
| 2026-12-28 | Stage 1, fixes 1 | `status.mjs`, Node.js 20.18.1, macOS | 85/85 | New tests for the findings of the review |
| 2026-12-28 | Stage 1, fixes 1 | Claude Code 2.1.358, Sonnet medium, headless | Case 5: A1, A2 and B1. Case 11: 11.1 to 11.4. Case 13: 13.2, 13.4, 13.10, 13.11, 13.13 and 13.14 | Only these cases were repeated after the fixes. A3 is partial again: see below. 11.3 first offered to move a registry with content, without changing anything. The rule was made explicit and it passed twice |
| 2026-12-28 | Stage 1, fixes 2 | `status.mjs`, Node.js 20.18.1, macOS | 90/90 | |
| 2026-12-28 | Stage 1, fixes 2 | Claude Code 2.1.358, Sonnet medium, headless | Case 5: B1, B2 and D. Case 11: 11.1 to 11.4. Case 13: 13.3, 13.5 to 13.9 and 13.12 to 13.14 | The cases that had not been repeated in fixes 1, and those of the section changed in fixes 2, *Other tools* in `setup.md`. B1, B2 and D in English |

**What ran with which instructions.** Case 5 A1 to A3, 13.2, 13.4, 13.10 and 13.11 ran last in fixes 1. After that only
*Other tools* changed in the instructions. 13.1 is the same request and situation as A1. Case 5 C ran once with an
agent's clones, before the fixes. Since then the `status` tests cover it.

**A3, partial.** `PROJECT.md` and the instruction block were created with the content shown in A2. Claude Code treats
`.git/info/exclude` as a sensitive file and denies editing it in a headless session, even with a rule that allows it. The agent reported it
and gave the lines to add. Once added by hand, it verified the result as `ready`. Approving that edit in an
interactive session was not tested.

**First attempts.** 13.10 and 13.11 stopped at first because the test session did not allow `mv`. The agent changed
nothing and said so. They passed with `mv` allowed inside the temporary folder.

## Pending

| What | Why |
|---|---|
| Cases 5, 11 and 13 in Codex, and whether Codex can write in the base folder | Needs the user's authorization |
| `configure` to a destination without data, and from shared to local | Only written in `setup.md` |
| Case 5, A3: editing `.git/info/exclude` with the agent | A headless session cannot approve it |
| Case 11, using task-ledger and sdd-lite, and working without them | Later stages |
| Case 5, continuing the same unit and its numbering | Stage 2 |
