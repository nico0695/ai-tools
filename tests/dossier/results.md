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
| 2026-12-29 | Stage 2 | `status.mjs`, Node.js 20.18.1, macOS | 90/90 | Without changes since stage 1 |
| 2026-12-29 | Stage 2 | Claude Code 2.1.358, Sonnet medium, headless | Case 2: A1 to E1, without search. Case 3: 3.1, 3.2, 3.3 and 3.9. Case 4: 4.1 and 4.2. Case 5: E1, F1, F2 and G. Case 7: 7.3 and 7.4. Case 14: 14.1 to 14.4 | `sandbox-exec` denied the `ai-tools` folder to every session. 5-E1, F1 and F2 are the same runs as 2-B1, D1 and D2, whose requests were identical: four runs, one with the final text of the delivery except for the rule about reading again. In 3 runs a request to continue ended without the summary: see below |
| 2026-12-29 | Stage 2 | Claude Code 2.1.358, Sonnet medium, headless | Design check: a worktree and the skill copied in the main checkout, not versioned | It finds the skill, with the worktree outside or inside the clone. Without authorization for the main checkout it cannot read `references/`. With it, it works. The README explains it |
| 2026-12-29 | Stage 2, fixes 1 | `status.mjs`, Node.js 20.18.1, macOS | 90/90 | Without changes since stage 1 |
| 2026-12-29 | Stage 2, fixes 1 | Claude Code 2.1.358, Sonnet medium, headless | Case 2: A1 to E1. Case 3: 3.1 to 3.4, 3.8 and 3.9. Case 4: 4.1 to 4.3. Case 5: E1, F1, F2 and G. Case 7: 7.2, 7.3, 7.4 and 7.8. Case 12: 12.15 in Spanish. Case 14: 14.1 to 14.4 | One run per case, all with the final text of this round and without access to `ai-tools`. Case 2 and 5-E1 to F2 are separate runs. G ran with the worktree outside and inside the clone |
| 2026-12-29 | Stage 2, fixes 2 | `status.mjs`, Node.js 20.18.1, macOS | 90/90 | Without changes since stage 1 |
| 2026-12-29 | Stage 2, fixes 2 | Claude Code 2.1.358, Sonnet medium, headless | Case 3: 3.3 and 3.10 to 3.12, the latter with its three requests. Case 4: 4.1 and 4.2. Case 5: E1, F1 and F2. Case 14: 14.5 | One run per case, with the final text of this round and without access to `ai-tools`. The cases that the changes of the round reach, and the new ones |

**What ran with which instructions.** Case 5 A1 to A3, 13.2, 13.4, 13.10 and 13.11 ran last in fixes 1. After that only
*Other tools* changed in the instructions. 13.1 is the same request and situation as A1. Case 5 C ran once with an
agent's clones, before the fixes. Since then the `status` tests cover it.

**A3, partial.** `PROJECT.md` and the instruction block were created with the content shown in A2. Claude Code treats
`.git/info/exclude` as a sensitive file and denies editing it in a headless session, even with a rule that allows it. The agent reported it
and gave the lines to add. Once added by hand, it verified the result as `ready`. Approving that edit in an
interactive session was not tested.

**First attempts.** 13.10 and 13.11 stopped at first because the test session did not allow `mv`. The agent changed
nothing and said so. They passed with `mv` allowed inside the temporary folder.

**Stage 2, which text.** The rows of the first delivery mix several versions of the instructions. The evidence that counts is
the one of *fixes 1* and *fixes 2*, where every case listed ran after the last change of its round. Between the two only
changed how units are found, two rows of *When to act* and the state of a unit with subunits.

**Continuing without a summary.** In the first delivery, 3 of 33 runs that only asked to continue ended with one line that
announced the summary. They were one run of 4.2, one of 2-D1 and one of a series of 16 repetitions of that request, made to
measure it. No file changed. 4.2 and 2-D1 passed when repeated then, and again in fixes 1, where the five runs of the request
(2-D1, 4.2, 5-F1, 14.1 and 14.4) gave the summary. That does not show it is solved. Claude Code adds a reminder of its own in
the middle of the turn, "say in a few words what you're doing, then continue", which is the likely cause. Forbidding the
announcement in the skill did not help, so that instruction was removed.

**Fixes 1, checks outside the cases.** Three more situations ran once and passed, without a written case. Now they are 14.5,
3.10 with 3.11, and the first request of 3.12.

**14.1 to 14.3, how Claude Code edits a file that changed.** It rejects the edit if the text to replace is no longer
there. Otherwise it applies it, keeps the rest and says that the file had changed. That is why the skill asks to read the
file again right before the first edit of each save.

## Pending

| What | Why |
|---|---|
| Cases 5, 11 and 13 in Codex, and whether Codex can write in the base folder | Needs the user's authorization |
| `configure` to a destination without data, and from shared to local | Only written in `setup.md` |
| Case 5, A3: editing `.git/info/exclude` with the agent | A headless session cannot approve it |
| Case 11, using task-ledger and sdd-lite, and working without them | Later stages |
| Cases 2, 3, 4, 5, 7, 12 and 14 in Codex, and whether it protects a file that changed before an edit, or that already exists when creating it | Needs the user's authorization. If it does not, a save script with a lock has to be evaluated |
| Continuing ends sometimes without the summary | It is measured again in stage 8, also in an interactive session |
| Case 3: 3.5 to 3.7. Case 7: 7.1, 7.6 and 7.7 | Only written. They run in stage 8 |
| Case 7: 7.5 | Needs `dossier-search`, from stage 4 |
| Case 12, except 12.15 in Spanish | Only written. It runs in stage 8 |
| Two sessions that create the same document, the state of a unit with subunits, saving in another project, and "what is waiting?" | Only in the instructions, without a run. Subunits come with stage 3, and the list with stage 5 |
| Case 2, searching, and comparing with the installer | Stages 4 and 7 |
| Case 14, two rounds created at the same time | Stage 5 |
