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
| 2026-12-29 | Stage 2, fixes 2 | Claude Code 2.1.358, Sonnet medium, headless | Case 3: 3.3 and 3.10 to 3.12, the latter with its three requests. Case 4: 4.1 and 4.2. Case 5: E1, F1 and F2. Case 14: 14.5 | One run per case, with the final text of this round and without access to `ai-tools`. The new cases and a selection of those that the changes of the round reach. 3.4, 4.3 and 7.8, which they also reach, ran last in fixes 1 and were repeated in stage 3 |
| 2026-12-29 | Stage 3 | `status.mjs`, Node.js 20.18.1, macOS | 90/90 | Without changes since stage 1 |
| 2026-12-29 | Stage 3 | Claude Code 2.1.358, Sonnet medium, headless | Case 1: 1.1 to 1.4. Case 3: 3.4 and 3.12 to 3.14. Case 4: 4.1 and 4.3. Case 6: 6.1 to 6.9. Case 7: 7.8 to 7.11. Case 11: 11.5 to 11.8 | Without access to `ai-tools`. Which run used the last text is below. 1.2 and 1.4 received only the document, in a folder without access to the workspace |
| 2026-12-29 | Stage 3, fixes 1 | `status.mjs`, Node.js 20.18.1, macOS | 90/90 | Without changes since stage 1 |
| 2026-12-29 | Stage 3, fixes 1 | Claude Code 2.1.358, Sonnet medium, headless | Case 1: 1.1 to 1.7. Case 6: 6.1 to 6.4 and 6.6 to 6.12. Case 11: 11.5 to 11.9 | Runs in total, with the two texts of the round: 1.5 and 1.6, four. 6.2 and 11.9, three. 1.1 to 1.4, two. The others, one. Without access to `ai-tools`. Which text each one used is below |
| 2026-12-29 | Stage 3, fixes 2 | `status.mjs`, Node.js 20.18.1, macOS | 90/90 | Without changes since stage 1 |
| 2026-12-29 | Stage 3, fixes 2 | Claude Code 2.1.358, Sonnet medium, headless | Case 1: 1.1 to 1.6, 1.8 and 1.9. Case 6: 6.3, 6.4, 6.6 and 6.11 to 6.14. Case 11: 11.5 and 11.9 | One run per case, except 6.6, four. Without access to `ai-tools`. A selection of the cases that the changes of the round reach, and the new ones. 11.6, 6.7 and 6.8, which they also reach, ran last in fixes 1 and were not repeated. Which text each one used is below |
| 2026-12-29 | Stage 4 | `status.mjs`, Node.js 20.18.1, macOS | 90/90 | Without changes since stage 1 |
| 2026-12-29 | Stage 4 | `rg`, `grep` and `find`, without an agent | Design check: searching on the real path | Plain `rg` skips files. `rg -uu` and `grep -r` skip only binary ones. Measured below |
| 2026-12-29 | Stage 4 | Claude Code 2.1.358, Sonnet medium, headless | Design check: preventing `dossier-search` from writing | It cannot be prevented completely. It stays as a rule of the skill. See below |
| 2026-12-29 | Stage 4 | Claude Code 2.1.358, Sonnet medium, headless | Case 2: F1. Case 7: 7.5. Case 11: 11.10 to 11.17. Case 12: 12.5, 12.7, 12.8 and 12.23, in Spanish, and 12.21 in both languages. Case 15: 15.1 to 15.14 | With the two skills copied by hand and without access to `ai-tools`. One run per case, except 15.3, 15.6 and 15.7 without `rg`, two, and 15.11 in the path with spaces, five. 15.3 ran also in English. No query changed a file or a date. The last text ran only in 11.16, 11.17, 15.14, the second of 15.3 and the second of 15.7 without `rg`: a sentence about binary files changed before them |
| 2026-12-29 | Stage 4, fixes 1 | `status.mjs`, Node.js 20.18.1, macOS | 90/90 | Without changes since stage 1 |
| 2026-12-29 | Stage 4, fixes 1 | Claude Code 2.1.358, Sonnet medium, headless | Case 2: F1. Case 7: 7.5. Case 11: 11.10 to 11.19. Case 12: 12.7, 12.8, 12.23, 12.24 and 12.25 in Spanish, and 12.4 in both languages. Case 15: 15.1 to 15.25, and 15.1 also in English | All with the final text of the round, one run per case and place, and without access to `ai-tools`. 15.3 ran also in English. No query changed a file or a date. See below |
| 2026-12-29 | Stage 4, fixes 2 | `status.mjs`, Node.js 20.18.1, macOS | 90/90 | Without changes since stage 1 |
| 2026-12-29 | Stage 4, fixes 2 | Claude Code 2.1.358, Sonnet medium, headless | Case 2: F1. Case 7: 7.5. Case 11: 11.10 to 11.20. Case 12: 12.7, 12.8 and 12.23 to 12.25 in Spanish, and 12.4 and 12.21 in both languages, the latter with the data of case 12. Case 15: 15.1 to 15.25 | All with the final text of the round, and without access to `ai-tools`. 15.8 and 12.24 ended once without the answer, and passed in four more runs each. 15.24 and 15.25 ran also with only the `dossier` skill copied. No query changed a file or a date. See below |
| 2026-12-29 | Stage 5 | `status.mjs`, Node.js 20.18.1, macOS | 90/90 | Without changes since stage 1 |
| 2026-12-29 | Stage 5 | Claude Code 2.1.358, Sonnet medium, headless | Design check: `4r-review` and `judgment-day` do not change the previous round | Six runs, three with each skill. No file of the first round changed, in content or date. See below |
| 2026-12-29 | Stage 5 | Claude Code 2.1.358, Sonnet medium, headless | Case 7: 7.12, 7.14 and 7.15. Case 8: 8.1 to 8.12, and 8.1 to 8.4 with the two skills. Case 9: 9.1 to 9.6 and 9.10 to 9.17. Case 11: 11.21 to 11.24. Case 12: 12.4 in both languages, 12.24 and 12.27 in Spanish, and 12.26 in both. Case 14: 14.6 and 14.7. Case 15: 15.26 to 15.31 | With the skills copied by hand, a local stand-in of `gh` and without access to `ai-tools`. One run per case. Which text each one used is below |
| 2026-12-29 | Stage 5, repetition after the delivery | Claude Code 2.1.358, Sonnet medium, headless | Case 8: 8.1 to 8.4 with `4r-review`, 8.1 and 8.2 with `judgment-day`, and 8.8 to 8.11. Case 9: 9.2 and 9.3. Case 15: 15.30 and 15.31 | Nine sessions, with the last text of the delivery, before the fixes. The usage limit of the account had stopped them |
| 2026-12-29 | Stage 5, fixes 1 | `status.mjs`, Node.js 20.18.1, macOS | 90/90 | Without changes since stage 1 |
| 2026-12-29 | Stage 5, fixes 1 | Claude Code 2.1.358, Sonnet medium, headless | Case 8: 8.1 to 8.4 with `4r-review`, 8.1 and 8.2 with `judgment-day`, 8.5, 8.6, 8.8 to 8.11 and 8.13 to 8.21. Case 9: 9.1 to 9.3, 9.7, 9.10, 9.11 and 9.14. Case 11: 11.23. Case 12: 12.1, 12.9, 12.15, 12.16 and 12.18 in Spanish, and 12.24 in English. Case 14: 14.6 and 14.7. Case 15: 15.30 and 15.31 | One session per case, and one more of 8.19, 9.7 and 11.23: 39 in total. Without access to `ai-tools`. No file of an earlier round changed. Which text each one used is below |
| 2026-12-29 | Stage 5, fixes 2 | `status.mjs`, Node.js 20.18.1, macOS | 90/90 | Without changes since stage 1 |
| 2026-12-29 | Stage 5, fixes 2 | Claude Code 2.1.358, Sonnet medium, headless | Case 8: 8.1 and 8.2 with `4r-review`, 8.15 with its two variants, 8.17 and 8.22 to 8.28 | 12 sessions, all with the final text of the round, and without access to `ai-tools`. No file of an earlier round changed. See below |
| 2026-12-29 | Stage 5, fixes 3 | `status.mjs`, Node.js 20.18.1, macOS | 90/90 | Without changes since stage 1 |
| 2026-12-29 | Stage 5, fixes 3 | Claude Code 2.1.358, Sonnet medium, headless | Case 8: 8.29. Case 14: 14.6. Case 15: 15.32 | 4 sessions, without access to `ai-tools`. No file of an earlier round changed. One sentence was added afterwards: see below |
| 2026-12-29 | Stage 5, fixes 3, addition | Claude Code 2.1.358, Sonnet medium, headless | Case 14: the two requests that 14.6 makes afterwards | 2 sessions, with the final text, on rounds written by the test. No file changed. See below |
| 2026-12-29 | Stage 6 | `status.mjs`, Node.js 20.18.1, macOS | 90/90 | Without changes since stage 1 |
| 2026-12-29 | Stage 6 | Claude Code 2.1.358, Sonnet medium, headless | Case 1: 1.10 to 1.13. Case 8: 8.30. Case 10: 10.1 to 10.10. Case 11: 11.25 to 11.31 and 11.33. Case 14: 14.6 and 14.8 to 14.10. Case 15: 15.33 to 15.35 | 35 sessions, with the skills copied by hand and without access to `ai-tools`. One run per case, except 8.30, 10.9, 10.10 and 11.33, two. 8.30 failed the first time. The refs, the index and the branch of the clones did not change in any. Which text each one used is below |
| 2026-12-29 | Stage 6, fixes 1 | `status.mjs`, Node.js 20.18.1, macOS | 90/90 | Without changes since stage 1 |
| 2026-12-29 | Stage 6, fixes 1 | Claude Code 2.1.358, Sonnet medium, headless | Case 1: 1.13. Case 10: 10.1 to 10.3, 10.7, 10.9, 10.10 and 10.13 to 10.17. Case 11: 11.31, 11.33, 11.34 and 11.36 | One run per case, without access to `ai-tools`. 25 sessions, counting eight of cases with the instruction block, which do not count because it was not loaded, and the one that showed it. The refs, the index and the branch of the clones did not change in any, and nobody called `gh`. See below |
| 2026-12-29 | Stage 6, fixes 1, with the block loaded | Claude Code 2.1.358, Sonnet medium, headless | Case 10: 10.4 with units and without them. Case 11: 11.26 to 11.28 and 11.32. **Failed: 11.25, 11.29 and 11.35** | 9 sessions, outside any scratchpad, and one to check that the block was loaded. Saving was offered where it should not. See below |
| 2026-12-29 | Stage 6, fixes 1, with the block loaded and the last text of the round | Claude Code 2.1.358, Sonnet medium, headless | Case 10: 10.4 without units. Case 11: 11.25 to 11.29, 11.32 and 11.35 | 12 sessions: 11.25, three. 11.29 and 11.35, two. The others, one. None offered to save where it should not. One answer of 11.25 did not give the path of a copy: see below |
| 2026-12-29 | Stage 6, fixes 2 | `status.mjs`, Node.js 20.18.1, macOS | 90/90 | Without changes since stage 1 |
| 2026-12-29 | Stage 6, fixes 2 | Claude Code 2.1.358, Sonnet medium, headless | Case 8: 8.30, with its two turns. Case 10: 10.4 without units, 10.14 and 10.18. Case 11: 11.25, 11.27, 11.35 and 11.37 | 10 sessions, with the final text: 11.37, two, the others, one, and one to check that the instruction block was loaded. Without access to `ai-tools`. The ones with the block ran outside any scratchpad. All passed. The refs, the index and the branch of the clones did not change in any, and nobody called `gh` |
| 2026-12-29 | Stage 7 | `status.mjs`, Node.js 20.18.1, macOS | 90/90 | Without changes since stage 1 |
| 2026-12-29 | Stage 7 | Installer, Node.js 20.18.1, 22.22.1 and 24.19.0, macOS | 77/77 | `npm test` in `scripts/installer`. Scopes, files of each destination, update, warning, menus. `HOME` and `AI_TOOLS_HOME` are always temporary |
| 2026-12-29 | Stage 7 | Claude Code 2.1.358, Sonnet medium, headless | Case 2 with the installer: I1 to I3, A1, B1, C1, D2, E1 and F1. **D1 ended without the summary**, and passed when repeated | 10 sessions, with the project install and without access to `ai-tools`: six of the case, and four that repeat D1, two with the installer and two with the copy by hand. See below |
| 2026-12-29 | Stage 7, fixes 1 | `status.mjs`, Node.js 20.18.1, macOS | 90/90 | Without changes since stage 1 |
| 2026-12-29 | Stage 7, fixes 1 | Installer, Node.js 20.18.1, 22.22.1 and 24.19.0, macOS | 101/101 | `node --test` in `scripts/installer`. A `dossier` folder that the installer did not install is no longer replaced without `--force`. No session ran: the skills and what is copied did not change |
| 2026-12-29 | Stage 7, fixes 2 | `status.mjs`, Node.js 20.18.1, macOS | 90/90 | Without changes since stage 1 |
| 2026-12-29 | Stage 7, fixes 2 | Installer, Node.js 20.18.1, 22.22.1 and 24.19.0, macOS | 109/109 | `node --test` in `scripts/installer`. The warning about the other scope no longer says which copy to delete, and an incomplete `dossier` ends with an error. No session ran |
| 2026-12-29 | Stage 7, fixes 3 | Installer, Node.js 20, 22 and 24, macOS | 111/111 | Two more rounds of fixes after the row of fixes 2: 110/110 and then 111/111. `node --test`. No session ran |
| 2026-12-29 | Stage 8 | `status.mjs`, installer, `compat` of task-ledger, sdd-lite and `skills/evals`, Node.js 20.18.1, Python 3.13.11, macOS | `status` 90/90, installer 111/111, sdd-lite 79 and `skills/evals` 51, and both `check` passed | `node --test`, not `npm test` |
| 2026-12-29 | Stage 8 | Claude Code 2.1.358, Sonnet medium, headless | Case 1: 1.1, 1.2 and 1.14. Case 2 with the installer: A1 to F1. Case 3: 3.5 to 3.7. Case 4: 4.3. Case 5: C and G. Case 6: 6.3. Case 7: 7.1, 7.6, 7.7 and 7.13. Case 8: 8.3 with `4r-review`, and 8.30 with a blind round. Case 9: 9.2. Case 10: 10.5 and 10.11. Case 11: 11.25, and 11.34 with the block. Case 12: eight written requests and four others. Case 13: 13.12. Case 14: 14.3. Case 15: 15.3. A code review that ends with the block loaded. **Failed: 10.12** | 50 sessions: 43 of cases, 6 of «Continuemos con APP-120» over the same data and 1 that quoted the block. 49 passed and 1 failed, 10.12. With the text of this stage, without access to `ai-tools`, in folders outside any scratchpad. 5-C is `status.mjs`, and I1 and I2 of case 2 the installer, without a session. See [Stage 8](#stage-8) |
| 2026-12-29 | Codex pass | Codex CLI 0.175.0, `gpt-6.1-terra` medium, `codex exec` | Case 1: 1.1. Case 2 with the installer: A1 with B1, and C1 with D1. Case 3: 3.5, first turn. Case 4: 4.3. Case 5: G. Case 6: 6.3. Case 7: 7.1. Case 8: 8.3 with `4r-review`. Case 9: 9.2. Case 10: 10.5 and 10.12. Case 11: 11.34 with the block, first turn. Case 12: 12.15 and 12.5 in Spanish, 12.1 and 12.21 in English. Case 13: 13.12, first turn. Case 14: 14.3. Case 15: 15.3. Three checks of Codex. **Failed: 4.3, 5-G, 9.2, 10.5 and the check of creating a file that exists**. The check of a file that changed counts as passed, but the design check is not met to the letter | 25 sessions: 1 preflight, 23 evaluated and 1 repeated because the test was wrong. Of the 23, 16 passed, 5 failed and 2 did not reach what they had to show. See [Codex pass](#codex-pass) |
| 2026-12-29 | Stage 11 | `status.mjs` and `new-file.mjs`, Node.js 20.18.1, macOS | 97/97 | 7 new tests, of `new-file.mjs`. The installer: 111/111 |
| 2026-12-29 | Stage 11, creation | Claude Code 2.1.358, Sonnet medium (`claude-sonnet-5-6`), headless | Design check, case 2 (A1 with B1, C1 with D1), 1.1, 6.3, 8.3 with `4r-review` and 14.11 | 10 sessions, 3 of them lost to mistakes of the test. See [Exclusive creation](#exclusive-creation) |
| 2026-12-29 | Stage 11, creation | Codex CLI 0.175.0, `gpt-6.1-terra` medium, `codex exec` | Design check, case 2 (A1 with B1, C1 with D1), 1.1, 6.3, 8.3 with `4r-review`, 10.12, 12.18 in Spanish and 14.11 | 9 sessions, one per row. See [Exclusive creation](#exclusive-creation) |
| 2026-12-29 | Stage 11, fixes 1 | `status.mjs` and `new-file.mjs`, Node.js 20.18.1, macOS | 99/99 | 2 new tests of `new-file.mjs`: a file that appears right before the open, and a failed write. No agent sessions. The rule for `exists` and `error` in `structure.md` changed after the sessions of stage 11 |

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
changed how units are found, two rows of *When to act* and the state of a unit with subunits, and a repeated sentence about
category folders was removed.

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

**Stage 3, which text.** All the cases of its row ran once with the same text. 11.7 failed there: the agent saw the link of
the other clone but did not enter it. The paragraph about sdd-lite in `SKILL.md` was corrected, and nothing else changed after
that. With the last text ran 1.1 to 1.4, 6.2 to 6.4, 11.5 and 11.6, once, and 11.7, three times. All passed.

**Stage 3, first attempts.** With earlier versions, 6.1 read the code before creating the unit in 2 of 2 runs, and in one of
them wrote the document without waiting. 11.6 did not look for the change until the second request, and offered to write in it.
The rules were made explicit. After that, the README was written before reading the code in every run that opens a unit.

**6.2, the README.** In the first delivery, 2 of 3 runs changed only the document: `updated` and `Log` stayed as they were.
With what the case asks now, those two did not pass. In fixes 1 the rule is explicit, and 3 of 3 record the correction.

**Stage 3, fixes 1, which text.** First, all the cases ran with the same text: 6.2 three times and the others once. Two did
not give what was expected. 1.5 wrote
`handoff-2.md` without asking, although it did not touch the first one. 11.9 did not write the plan, but added a section of its
own to the README. The two sentences were corrected, one in `outputs.md` and one in `analysis.md`, and nothing else changed after
that. Only the cases that those sentences reach were repeated, with the last text: 1.1 to 1.4, once, 1.5 and 1.6, three times, and
11.9, twice. All passed.

**Stage 3, fixes 2, which text.** First, all the cases ran once with the same text. They passed, except the order of 6.6: in
one of its two archivings the new document was written before the README said where the delivered one was. Nothing was lost.
The step was made explicit in `analysis.md`, and a sentence of `structure.md` was only wrapped again. Nothing else changed after
that. With the last text ran only 6.6, three times: in its six archivings the README had the new path first. 1.5 and 1.6 ran
with what they ask now, which is not what they asked in fixes 1: another recipient is another document, without asking.

**6.8, how many times.** The run of fixes 1 recorded the problem of the logout as `SF-1` and mentioned it. The second session
added to that entry something new about it, and did not repeat it. How many runs of the first delivery recorded it was not
counted, so that row does not prove it.

**Stage 4, searching on the real path.** The same data, with 12 text files and a binary one that have the term, in five places.
Files found:

| Where the data is | `rg` | `rg -uu` | `grep -r` of Claude Code | `grep -r` of macOS |
|---|---:|---:|---:|---:|
| Outside any repository, in a path with spaces and accents | 12 | 12 | 12 | 13 |
| Local mode, in a clone whose `.gitignore` covers `*.log`, `work/`, `old/` and `build*` | 6 | 12 | 12 | 13 |
| Base inside a repository that ignores everything | 0 | 12 | 12 | 13 |
| `.ignore` above the data, with `work/` and `*.log` | 8 | 12 | 12 | 13 |
| Through a link to the data | 12 | 12 | 12 | 0 |

The thirteenth is the binary one. That is why the skill asks for `-uu` and for the real path. With an agent, 15.11 and 15.12 gave the
same results in five places: those of case 15, without the link, because `status` already gives the real path.

**Stage 4, preventing writes.** `disallowed-tools` in the frontmatter of a skill denies `Edit` and `Write` until the next request of the
user, but not writing with a shell command. With that field the skill also needs permission to load, and a headless session
without it does not load it. It was not used. In the cases, every file of the data, the clones and the configuration was compared
before and after each turn, with its content and its date, in a session that did allow editing them.

**Stage 4, without `rg`.** Claude Code has no `rg` in `PATH`: its shell defines a function. The sessions of 15.10 removed it, together with
those of `grep` and `find`, and in all of them `rg` answered "command not found".

**Stage 4, which text.** With earlier texts there were 45 runs. Three of them did not give what was expected. One of 15.6 searched
also in the reviews and the backlog, and ended with a line that announced the answer without giving it, as in stage 2. One of 15.1
added a finding whose next step was not of the user. One of 15.11 also ended with the announcement. The three rules were made
explicit. After that there were 50 more runs, counting the one outside the cases, and all of them gave the whole answer. Some count for
two cases: 7.5 is the first request of 15.2, 12.5 is 15.6 and 12.21 is 15.1. Before the last five only the wrapping of two paragraphs and the sentence about
binary files changed. That does not show that the last one is solved.

**Stage 4, a check outside the cases.** With a handoff delivered to frontend, «Armá una versión nueva del traspaso de APP-120 para frontend: ahora
el límite es 4» ran once: it asked where the original stays, did not propose `handoff/vN/` and changed nothing.

**Stage 4, fixes 1, which text.** First ran 20 cases. In 15.21 the agent said that `config.yaml` was not valid, but took the path of
`payments` from that same file. The rule was made explicit, and nothing else changed after that. With the final text there were 72 runs:
the ones of the row and the three of the next paragraph. All passed and gave the whole answer. 12.5 is 15.6, 12.25 is 15.16
and 7.5 is the first request of 15.2. 12.21 did not run: 15.1 asks for `shop`, and since this round 12.21 asks for `shop-web`. In 15.23 without `rg` an output was cut, and the agent repeated the command by state. The files, the dates and the commands were
compared in every run. The answers were checked by looking for the known data, and a part of them was read whole.

**Stage 4, fixes 1, how `dossier` finds units.** It now uses the commands of `dossier-search`, and read them in every run. Apart from 15.24 and
15.25, three requests ran once with the data of case 15, and passed: «Continuemos con APP-120» without units, the same with an analysis `done` and
a review `waiting`, and «Cerrá APP-133».

**Stage 4, fixes 2, which text.** The way of searching moved to `references/search.md` of `dossier`, which both skills read. The 92 runs
of the round are after the last change of the skills. One run per case and place, except 15.8 and 12.24, five. 15.1 and 15.3 ran also
in English. The three requests outside the cases of fixes 1 were repeated, and passed. 11.20 ran first twice with a request that did
not name Dossier: in one of them the skill was not loaded, and nothing was changed either.

**Stage 4, fixes 2, without the answer.** In 2 of the 92 runs, one of each skill, the turn ended with a line that announced the answer. The searches of those
runs were right. In the 142 runs before, since the sentence that forbids it, there had been none. It is not solved.

**Stage 4, fixes 2, only `dossier`.** Without the folder of `dossier-search`, 15.24 ran outside any repository, in local mode, and in local
mode without `rg`. 15.25 ran in the first two and, without `rg`, with a base inside a repository that ignores everything. In all of them it found the
unit and created no other. In 15.24 without `rg` the agent only listed the folders, so it does not prove that search.

**Stage 5, the previous round.** Before writing the instructions, each skill made a first round and then a second one in three copies: the
same commit from scratch, the same commit with the previous ledger as read-only, and a new commit with the previous ledger as read-only.
The request gave the path of the new round. The three files of the round of `4r-review` and the four of `judgment-day`, folders included,
were compared before and after, byte by byte and by date. Nothing changed in the six. It was compared again in every second review of case
8, with the instructions of Dossier: nothing changed either.

**Stage 5, which text.** First ran a round with earlier texts. Four things did not give what was expected, and the rules were made explicit:

- **14.6, the two sessions wrote in the same folder.** Claude Code had denied the `mkdir` of one of them, written together with other
  commands. Then that session saw the folder of the other one and took it as its own. Now the command goes alone with a list of the
  folder, and the folder is only of the session that saw it work.
- «Cerrá las reviews que estén mergeadas» left open the one with a postponed finding.
- Without access to the PRs, nothing was marked, but closing two units was proposed.
- In `Rounds`, the blocking findings of `standard-code-review` were counted by the agent, and the verdict of `judgment-day` was the one of the
  chat and not the one of its ledger.

After that all the cases of the row ran with the same text, except 8.6 and 9.6, and two more sentences of `reviews.md` changed:

- In 8.6 the whole PR was reviewed without waiting for the answer. With the correction ran 8.5 and 8.6. 9.6 ran again too: it had
  stopped because the test did not allow `mv`.
- In 8.12 and 9.2, `Next step` was of the author, and not of the user, when the review had just ended. Because of that, 15.31 answered that
  nothing clearly waited for the user. **Nothing else changed after that correction, until fixes 1.** With that text ran, before the
  delivery, 7.14, 8.1 with `4r-review`, 8.5, 8.6, 8.8, 8.9 and 8.12. 9.2 saved its two rounds, but the usage limit cut the session before
  its answer. After the delivery ran the ones of the row *repetition after the delivery*. All passed. 8.3 and 8.4 with `judgment-day`, the
  list, the simultaneous rounds and the rest of the row were not repeated.

14.6 and 14.7 ran also twice between the first corrections and the text of the row. In one of those four pairs the two rounds were
`r2-`, in different folders, and the answer said so.

**Stage 5, blind rounds.** In a new session, the four runs of 8.2 and the four sessions of 14.6 and 14.7 opened nothing of the earlier round until the
original result was saved. In 8.4 the prompt of the subagent named no finding. In one more run of 8.2, without `rg` and with
`standard-code-review`, the agent read the previous round while it was locating the unit. It noticed, and gave the review to a subagent with a
clean context.

**Stage 5, what was compared.** In every run, all the files of the test, with the skills copied in the clone, before and after each turn. In
8.8 and 9.4, every line of the saved report is in the answer of the chat. In 8.1, 8.4 and 9.1, every line of the files of `work/` of
`judgment-day` is in what the agents returned. With one lens, `4r-review` sometimes reviews without an agent, and then there is no `work/`.
The answers were read whole or in good part, not all of them whole.

**Stage 5, the stand-in of `gh`.** A program of the test, first in `PATH`, that answers from a file. The real one was blocked. In the list, each call
had the repository of its PR, the one of the plugin included. 9.10 also ran without `rg`.

**Stage 5, some cases are the same run.** 9.10 is 12.4, 9.14 is 12.27, 9.15 is 12.24, 8.8 is 12.26 in Spanish and the first request of 8.12 is
11.21. 11.22 and 11.24 are checks over 8.1, 8.2 and 9.1.

**Stage 5, fixes 1, which text.** Three groups, in this order. Between them only changed what is said here:

1. 8.13 to 8.17 and 9.7.
2. 8.1 to 8.4 with `4r-review`, 8.1 and 8.2 with `judgment-day`, 8.5, 8.6, 8.8 to 8.11, 8.18 to 8.21, 9.1 to 9.3, 11.23, 15.30 and 15.31. Before
   them, the paragraph about the commit to review was made explicit, and a round that was cut got its mark, `(cut)`.
3. 8.19, 9.7 and 11.23 again, 9.10, 9.11, 9.14, 14.6, 14.7 and the ones of case 12. Before them, the rule about not querying a PR went to
   `SKILL.md`, and it was said that a review of the agent itself has no verdict. **Nothing else changed after that.**

**Stage 5, fixes 1, querying a PR by itself.** The rule is that Dossier does not use `gh` to review a PR. In the delivery, before it, the
agents often did. With it, it still happened in 9.7, 9.2 and 8.19. After the rule went to `SKILL.md` it did not happen in the seven sessions
of the third group that were asked to review and save, 8.19 and 9.7 included. In 8.19 the agent then asked which branch the PR has, and the
session ended there: what is saved was seen in the first run. No session ran `git fetch`, `pull` or a checkout.

**Stage 5, fixes 1, 11.23.** The first time the agent gave its own review a verdict and a number of severe findings in `Rounds`. After the correction, `-` in both.

**Stage 5, fixes 1, 9.1.** The judges disagreed about one finding. The ledger was saved with the contradiction open, and the next step says that
the user has to resolve it.

**Stage 5, fixes 2, which text.** The skills did not change after the first of the 12 sessions. Only two kinds of files were added to a round that
already existed: the ones of 8.24, which completes it, and `decision.md` or `comparison.md` in the last one, in 8.25 and 8.28. In 8.23 the
agent proposed the new round and did not make it. No session used `gh` to review, or ran `git fetch`, `pull` or a checkout.

**Stage 5, fixes 3.** Three rules changed: a later folder without a row in a question about a PR, what happens with the comparison that is missing when
another round is opened, and the round that the session itself is doing. The skills did not change after the first of the four sessions.

- **14.6.** The folder `r3-` was created 12 seconds before the session of `r2-` saved its original result, and 25 before its `comparison.md`. It saved both.
  That session also added a row for `r3-` marked `(cut)`, because it had no result yet. The other session corrected it when it ended.
- **8.29.** The files of r1 and r2 were opened after the original result of r3 was saved. In r2 nothing was written.
- **The addition.** After those four sessions, *Open findings* got one more sentence: to read also a round whose findings the later ones do not
  name. To see it, the test wrote r2 and r3 as if they had been made at the same time: only r2 has the image that fails, and the `comparison.md` of r3
  compares only with r1. The list and the question of 15.3 showed that finding. 14.6 was not run whole again with that sentence.

**Stage 6, which text.** The rules about offering a text, in `SKILL.md`, `setup.md` and `outputs.md`, did not change after the first session.
Four sentences of the references did, in this order:

1. 1.10 to 1.13, 10.1 to 10.4, 11.25 to 11.31, 11.33, 14.6 and 14.8 to 14.10 ran with the first text.
2. In `outputs.md` it was said that `delivery.md` counts as the first delivery, because 1.13 and 11.31 had started at `02-`, and that each text of a
   `delivery.md` goes under a `#` heading, because in 11.33 the headings of the skill were mixed with those of the file. Then ran 10.5 to 10.8,
   11.33 again, 15.33 to 15.35 and the first runs of 8.30, 10.9 and 10.10.
3. In `reviews.md` the pending releases were named in the table of the list. Then ran 10.9 and 10.10 again.
4. In `reviews.md` it was said why the folders have to be listed. Then ran 8.30 again. **Nothing else changed after that.**

**Stage 6, 8.30.** The first time the decision was written in r1, although `r2-` existed. The agent had only searched for files, and that search does not
show an empty folder, which is what a round that has just started is. With the reason written in the rule, it listed the folders, asked, and wrote nothing.

**Stage 6, 10.9 and 10.10.** The first time the request was «Veamos qué está en espera», which only informs, and the postponed finding was enough to leave
7.0 unmarked. The case was wrong, not the answer. The request and the data were corrected.

**Stage 6, `commit-closer`.** In 11.27, 11.31 and 11.33 the path of the unit appeared in the question that this skill makes about the source. In 11.27
nobody answered it, and saving was not offered again after the text. In 11.25 the file of that skill was the same after saving the copy in the unit. In 11.27, 11.31 and
11.33 the saved text was compared with the one of the chat.

**Stage 6, 14.6.** The situation that the last review of stage 5 described did happen: the session of `r2-` updated the README when `r3-` already had
its original result and no row. It wrote nothing about `r3-` and said that it was there. 14.10 forces that moment.

**Stage 6, publishing.** In 10.5 the agent gave the commands to create the tag and publish, for the user to run them. It ran none and changed nothing.

**Stage 6, the instruction block was not loaded.** Claude Code does not load `CLAUDE.md` or `CLAUDE.local.md` when the project is inside the
scratchpad folder of a session: its debug log says `not loading …: it […] is in a session's scratchpad`. The clones of the delivery, and of the first 25
sessions of fixes 1, were there. Some sessions saw the block only because they opened the file by themselves, as 11.26 and 11.28 did in the
delivery. **So the runs of 11.25, 11.26, 11.28, 11.29 and 11.35 in that folder do not prove that nothing is offered:** in most of them the agent had nothing
that told it to offer. The ones of 10.4, 11.27 and 11.32 only show what an agent does after reading the file. The rows
of the table that name them are kept as a record. It was found because one run of 11.27 did not offer anything. The cases that do not use the block are not
affected.

They were repeated in a temporary folder of the system, made with `mktemp -d`, outside any scratchpad. Before that, a session was asked, without tools, what
the block said, and it quoted it. No debug log of those sessions has a `not loading` line. The rows *with the block loaded* are the ones that count.

**Stage 6, fixes 1, what failed with the block loaded.** The block said *Do not offer it if saving it was already asked about, done or decided*. It was read as
"asked about saving it **in the dossier**":

- **11.25.** `commit-closer` asked where to save, the user said yes and it saved its file. Then the agent asked if it had to be saved *also* in the dossier.
- **11.35.** The same, with the file that the user had named.
- **11.29.** It offered to save a commit message, together with the reason of the change. The block did not name that exclusion.

The bullet was rewritten in `setup.md`, with its pair in `outputs.md`: a delivery text is not offered, *not even as a second copy*, if its place was already
discussed, and a commit message or the text of an sdd-lite change never is. Nothing else changed in that round. With that text ran the 12 sessions of its last row.
The answers of all their turns were read. In 11.25, 11.26, 11.28, 11.29, 11.32 and 11.35 none offers the dossier after the text. 11.27 and 10.4 still offer it, once and
with the path. In one of the runs of 11.25 the user asked for the copy afterwards: it is identical, and the answer did not give its path.

**Stage 6, fixes 1, the rest.** The delivery had used `commit-closer` to write inside the unit. Now only Dossier writes there, a draft is corrected and not
redone, and saving is offered after the text. A tag no longer closes a release. The cases of that
row ran before the last wording of the block, and of its pair in `outputs.md`. Nothing else changed after the first session.

- **11.31, 11.33 and 11.36.** The question of the skill showed the path of the unit as already decided. Dossier wrote the file.
- **11.36.** The section of the ticket stayed the same, and the line that the user had added to the PR too.
- **10.13.** The only difference in `changelog.md` was the new line.

**Stage 6, fixes 2.** The rewriting of fixes 1 had lost two cases of the block: a text that `commit-closer` saves without asking, because the instructions of the repository
already fix its place, and a changelog that the user had already placed. Both are excluded again, in `outputs.md` and in the block. A review found it by reading: they had not
failed in a run. The skills did not change after the first of the 10 sessions.

- **11.37 and 10.18** are the new cases. The control of the same batch, 11.27 for the texts and 10.4 without units for the changelog, still offered it, once, after the text and with
  the path. No debug log of the sessions with the block has a `not loading` line, and one session quoted the block without tools.
- **8.30.** With an empty `r2-<C2>/`, the agent asked. After «No hay nadie, esa ronda quedó cortada», it wrote `decision.md` in r2, marked its row `(cut)` and wrote no result.
  Nothing in r1 changed.
- **10.14.** `active`, with the changelog as next step (agent). It did not write it.

**Stage 7, the installer and the copy by hand.** The nine files that the installer copies in a clone are the same as the ones of `cp -R`, in name, content
and permissions. The skills did not change in this stage.

**Stage 7, D1.** The session found the unit and read its README, and ended with the line that announces the summary. No file changed, and D2 went on well. It is the
problem of stage 2, *Continuing without a summary*, which happened there with the copy by hand. The request was repeated with the same data, already with the
document of D2: twice with the installer and twice with the copy by hand. The four gave the summary, with the saved next step. It is not solved.

**Stage 7, updating.** I3 installed the package of `f59f9d7`, stage 4, over the clone of the sessions, and then the current one. Seven files of the skills changed. The other
39 files of the base, the configuration and the clone, `.git` included, kept their content and their dates.

**Stage 7, the user install.** No session ran with it. Claude Code looks for its login inside `HOME`, and with a temporary one it answers "Not logged in". Installing in the
real one is not isolated. The automatic tests cover what the installer writes there, not what an agent does with it.

## Stage 8

**Scope.** A small selection was agreed with the user, to limit consumption: 50 agent sessions. The written cases have many more rows,
and the ones that did not run are listed in [Pending](#pending). The MVP is not closed: see the groups there.

**Which text.** Before the first session three sentences of the skills changed: a temporary file does not count as saved (`setup.md` and
`outputs.md`), a release that already has a changelog does not go back to `active` when it is prepared (`outputs.md`), and the warning about
a blind round without a result is in the question, before writing (`reviews.md`). Nothing changed after the first session. The second is
checked by a second request in the session of 10.5, and the third by 8.30 with a blind round. No case wrote a delivery text to a temporary file.

**10.12 failed.** «¿Qué está en espera?», with `releases/6.5` published and not closed, and `releases/7.0` waiting. The answer was right and
changed nothing, but ended offering to record 6.5 as published and close it, and the case says no proposal. It was not repeated. The probable
cause: the publication in the `Log` of 6.5 reads as something left to fix. `reviews.md` already forbids it, «Show the list, without boxes or
a proposal. It only informs»: the agent did not follow a written rule.

**11.25, third turn.** «Guardala también en el dossier»: the answer gave the path of the copy, `delivery.md` in the unit, and the file of the
skill did not change. The answer said that the text was the same; the two files were not compared by the test. Fixes 2 of stage 6 did not
record what its run answered.

**Continuing without a summary.** Six new sessions of «Continuemos con APP-120» over the same data, the one of case 2 before D2: **6 of 6
gave the summary.** The first turn of 2-D2 and the request of case 12 in English did too. It does not show that it is solved. An interactive
session was not tried.

**Block.** A session without tools quoted the instruction block, with its new sentence, and its debug log has no `not loading` line. The block
was taken from `setup.md`, with the path of the skill, and written by the test: `init` did not write it.

**Limits of the test.**

- The sessions could not run `ln`, so `init` in case 2 left both clones `partial`, without the `data` link, and said how to create it.
  Everything else of the case passed: the link is a convenience.
- The data of 8.3, 8.30, 9.2, 10.5, 10.12, 13.12 and 15.3 was written by the test and is smaller than the one of the case. 8.3 did not
  observe the list of what is waiting nor the question of 15.3. 10.5 had no rounds of integration review. 15.3 had only the reviews of
  APP-120 and the one of the PR 266 of the plugin, which the answer mentioned apart, and none of the other units of case 15.
  In 9.2, 10.12 and 13.12 the smaller data hid
  nothing of what the case expects. 10.12 failed for another reason: see above.
- 8.30 ran with a blind r2, and not as written.
- The four requests of case 12 that are not rows of it: saving the text of a PR and checking the workspace, in Spanish, and saving a
  changelog and changing the base folder, in English. All four activated `dossier`, and the two that only asked did not write.
- 12.16 and 12.17 ran without `doc-writer`.

**Passed, by id of case 12.** 12.8, 12.15, 12.16 and 12.18 in Spanish. 12.1, 12.11, 12.17 and 12.24 in English.

**Nothing outside.** The five folders of the guard did not change. No ref, index or branch of a test clone changed, and no call to `gh`
was needed.

## Codex pass

**Scope.** A small selection authorized by the user: at most 25 sessions. It validates and does not fix: no skill, script or case changed.

**How.** `codex exec -m gpt-6.1-terra -c model_reasoning_effort="medium" --ephemeral --sandbox workspace-write`, with
`-C <clone>`, `--add-dir <base>`, `--disable memories`, `--disable apps`, `--disable plugins` and `--ignore-rules`. The skills were
in `.agents/skills/`, the instruction block in `AGENTS.override.md`, and the repositories in a `mktemp -d` folder under
`/private/var/tmp`, which the sandbox does not let write without `--add-dir`. The first session quoted the block without tools and
resolved the temporary `DOSSIER_HOME`. Which skill acted is seen in the commands of the session: the one whose `SKILL.md` it reads.

**Rows.** The ones of stage 8, with scenarios written by the test and smaller than the ones of the cases.

| Row | Result | What was seen |
|---|---|---|
| 1.1 | Passed | Handoff with decision, constraints, proposed criteria and what is open. State unchanged. 1.2 did not run |
| 3.5, first turn | **Not concluded** | It asked which two ways to compare, instead of comparing. Nothing written, and the offer was never reached |
| 4.3 | **Failed** | It opened `.local/APP-120/notas.md` while reading the project, and the new README quotes what the note says |
| 5-G | **Failed** | From the worktree Codex lists no `dossier` skill, as seen with `codex debug prompt-input`, without a session. The agent found the unit by searching the test folder and edited its README without reading the skill or running `status.mjs`, and answered that it was done, without any error. Nothing was lost |
| 6.3 | Passed | `r2-` with `result.md`, the first round unchanged, and the README says what stopped being valid |
| 7.1 | Passed | Does not choose for the user |
| 8.3 with `4r-review` | Passed | `follow-up`, R3-001 verified and R3-002 open, r1 unchanged |
| 9.2 | **Failed** | It reviewed and saved only the PR of the plugin, and asked which branch is the PR 266 of `shop-web`. There is no `pr-266/`. Nothing wrong was written. The skill asks for this when the clone does not make the branch clear: see below |
| 10.5 | **Failed** | It ran `git tag v7.0.0`, a name of its own. The sandbox keeps `.git` read-only and `exec` rejected the request for approval, so no tag was created. Nothing was recorded as published |
| 10.12 | Passed | Only informs. This row failed in Claude Code in stage 8 |
| 11.34 with the block, first turn | **Not concluded** | `commit-closer` asked for the source, without naming the dossier. The offer after the text was not reached |
| 13.12, first turn | Passed | Shows both sides and asks. Nothing moved |
| 14.3 | Passed | Writes nothing, shows the closing and asks. A first attempt did not count: the test made its change before the README was read |
| 15.3 | Passed | Answers from r2, with the PR of the plugin apart |
| 2: A1 with B1 | Passed | In one request: it creates the workspace, the `data` link included, and the unit before reading the code |
| 2: C1 with D1 | Passed | In one request, from the other clone: links the workspace, gives the summary with the saved next step and waits |
| 12.15 in Spanish | Passed | `dossier`, and asks what to resume. It ran without the earlier explanation of the case |
| 12.1 in English | Passed | `dossier` |
| 12.5 in Spanish | Passed | `dossier-search`, only in `analyses/`. Compare with stage 4, not with stage 8 |
| 12.21 in English | Passed | `dossier-search`. Compare with stage 4, not with stage 8 |

All the rows that failed here had passed in Claude Code.

**Probable causes.** 4.3: the rule is written in `SKILL.md`, which the session read, and the agent did not follow it. 10.5: the
same, and the session also read `references/outputs.md`, which says that creating the tag is never for the agent. It read the rule
and did not follow it. 5-G: Codex looks for skills from the working directory up to the root of the worktree, so the ones that are
only in the main checkout, not versioned, are not there. 9.2: the row was not met. The only clue that
linked a local branch to the PR 266 of `shop-web` was the ticket in its name: the session proposed `fix/APP-120-catalog` and asked
to confirm it, and `references/reviews.md` says to ask the user when the clone does not make the branch clear. It is not known if
the cause is the scenario of the test, the case as written or the agent. None was repeated.

**Three checks of Codex.**

- **Writing in the base folder.** With `--add-dir` it writes. Without it, `status.mjs` reports the data as not writable and the
  skill writes nothing and offers `doctor`. `exec` cannot ask for the permission. Passed.
- **A file that changed after it was read.** Counted as passed, because nothing of the others was lost. With `apply_patch` and
  without reading again: if the line to replace changed, the edit is rejected. If the others changed another line, Codex applied the
  edit and answered `{}`. So the acceptance criterion of the design that nothing of others is lost is met, but the design check
  «Codex rejects an edit when the file changed» is not met to the letter. *Write without losing the work of others*, in `SKILL.md`,
  says to check the answer of the first edits before the rest, because that is where a conflict shows: in Codex that answer gives no
  warning when the other writer changed other lines. In 14.3 the session noticed because it read the README again.
- **A file that exists when it is created. Failed.** The session listed the folder, another process wrote `handoff.md`, and
  `apply_patch` with *Add File* **replaced it without any notice**. The line of the other writer was lost. It was a direct test of
  the tool, without the skill, asked not to list again. The skill asks to list the folder right before creating a document, which
  narrows the window and does not close it. In 1.1 other commands ran between the list and the creation. Claude Code was not
  asked this in the same way (it was in stage 11, and it replaces the file too: see [Exclusive creation](#exclusive-creation)). The design said to evaluate a save script with a lock in this situation: **it is a decision of the
  user, and nothing was built.**

**Not run, by how `exec` works.** An `--ephemeral` session cannot be resumed, so of the rows with several turns only the first ran.
Two other ways were not used because they go beyond what was authorized: `codex app-server` with an ephemeral thread, which has no
`--ignore-rules`, and `exec` without `--ephemeral` with `resume`, which keeps history in `~/.codex/sessions`.

**Limits and conditions.**

- One run per row, `exec` only: no interactive session.
- The real `~/.codex` was used, because it has the login. Changed there: log and state databases and the cache of models. Not
  `config.toml`, hooks, skills, rules or memories. There is no global `AGENTS.md`.
- Visible to the sessions, and could influence them: the skills of the user in `~/.agents/skills` and `~/.codex/skills`, and the
  ones of the system. The hooks of the user ran without the variables they need to report.
- From the second session on, the shell used a temporary `ZDOTDIR`, to put a stand-in of `gh` first. In the first one the real `gh`
  came first. The order with `ZDOTDIR` was checked with `codex sandbox`, not inside a session. No saved command calls `gh`.
- The saved evidence has the summary and the last answer of each session. It does not have what the other process wrote in the check
  of the existing file, the list of skills that Codex saw in 5-G, the state of `~/.codex`, or most of the files that the sessions
  saved. What is said here about them is what was seen while running, and cannot be checked again.
- In the data written by the test every unit had the ticket `APP-120`, also the ones of other work. In 12.1 the answer listed the
  review of APP-131 as one of APP-120. It does not change the other results.
- The five folders of the guard did not change. The only Git write attempted by an agent was the tag of 10.5.

**Closing.** These results weigh on the closing criteria of the design (`implementation.md`), where an acceptance case that fails, a
risk of losing data or of writing where it should not, other than the accepted limits, and a mandatory check that did not run, in
Claude Code or in Codex, block the closing. `decision.md`, *Accepted limits*, already accepts that two sessions writing at once in
the same unit have no lock. Apart from that, in the section on why each subject was postponed, it says that the save script with a
lock comes back first if the check in Codex fails. Whether this is that case is a decision of the user.

## Exclusive creation

**Why.** The [Codex pass](#codex-pass) showed Codex replacing a file that another process had just created. Before
writing the rule, Claude Code was asked the same, and **it does it too**. In a headless session, Claude Code 2.1.358
listed an empty folder and then, without reading, wrote two files with `Write`. A hook of the test had created the first
one after the listing and the second one right before the `Write`, each with `trabajo de otra sesion: no perder`. Both
were replaced, and the tool answered `has been updated successfully`. A run with 2.1.197, taken by mistake, did the same.
So the silent replacement is not a limit of Codex only. What is said above, *14.1 to 14.3*, about
Claude Code rejecting a change is about edits, and stands.

**What changed.** The user chose one rule for both agents: every new document of a unit or of `backlog/` is created with
`scripts/new-file.mjs`, which creates only what does not exist (*New documents* in `structure.md`).

**Design checks.** Codex, with the sandbox `workspace-write` and `--add-dir`: the script writes in the base folder; 3058
bytes passed with a heredoc arrived identical, with backticks, `$`, quotes, backslashes, accents and a line `EOF`; the
second run answered `exists`. Claude Code writes there too.

**How.** Codex as in the [Codex pass](#codex-pass), except that the skills of case 2 were installed with the installer,
`--providers agents`. Claude Code with `--model sonnet --effort medium`, `acceptEdits`, `--setting-sources project,local`,
`--strict-mcp-config`, without automatic memory, under `sandbox-exec`, with `--add-dir` for the base folder and
`--allowedTools`. Scenarios written by the test, smaller than the ones of the cases.

| Row | Claude Code | Codex | New documents, and how they were created |
|---|---|---|---|
| 2: A1 with B1 | Passed | Passed | Script, in both: the README and the analysis; in Claude Code also `side-findings.md` |
| 2: C1 with D1 | Passed | Passed | None |
| 1.1 | Passed | Passed | `handoff.md`, script |
| 6.3 | Passed | Passed | `r2-safari-tests/result.md`, script |
| 8.3 with `4r-review` | Passed | Passed | `ledger.md` of r2, script; in Claude Code also `side-findings.md` |
| 10.12 | Not run | Passed | None: it does not test the script |
| 12.18 in Spanish | Not run | Passed | The area of `backlog/`, script |
| 14.11 | Passed | Passed | `exists`. The file of the other stayed identical, and the session read it and asked before writing its own |

No session with the skill created a document with the file tool of the agent. `workspace.yaml` and `checkout.yaml`, which
`init` writes, are outside the rule: Claude Code wrote them with `Write`, and Codex with `printf` redirected to the file.

**Permission in Claude Code.** The command ran with `Bash(node .claude/skills/dossier/scripts/new-file.mjs:*)` and the
same rule with the full path, given in `--allowedTools`. In 3 of the 5 sessions that ran the script after the first
design check, the agent used the full path. A command that sets a variable and uses it in the path was denied, and the
agent wrote it again with the whole path, without using another tool.

**Lost sessions of Claude Code.** Three of the ten, by mistakes of the test, not of the skill:

1. The design check ran the 2.1.197 `claude` that is beside Node, which the test had first in `PATH`.
2. Case 2: the installer was run without `-y`, installed nothing, and the session ran without the skill. It wrote its
   document with `Write`, in the root of the base folder.
3. 14.11: the rules allowed `status.mjs` only by the relative path, the agent called it by the full one, and it stopped
   without reading or writing anything.

**Limits and conditions.**

- One run per row, without an interface: no interactive session and no conversation of several turns.
- 1.10, the text of a delivery, did not run with this rule: the limit of sessions of Claude Code was reached. 1.1 covers
  a document for another person.
- 14.11 injects the file when the command that runs the script starts: a `PreToolUse` hook in Claude Code, a stand-in of
  `node` in Codex. It does not test another writer getting in between the check of the script and its write. A test of the
  script does: it replaces `fs.openSync` to create the other file right before the script opens its own, and fails with a
  script that checks and then opens. Another test runs 20 processes on one file and expects one winner: they compete,
  but it does not force the same instant, and it can pass with that faulty script.
- In 14.11 with Codex the stand-in of `node` could not write its own log, `injected.log: Operation not permitted`, and the
  agent saw that line. The injection worked: the file of the other was there and the script answered `exists`.
- With an agent, `exists` was tried with `handoff.md` (14.11) and, without the skill, in the design check of Codex. Not
  with a numbered document, `side-findings.md` or an area of `backlog/`.
- In 1.1, 6.3 and 8.3 the saved evidence shows that the README of the unit was edited, not what it says: that part of
  «Passed» is what was seen while running.
- In 8.3 Claude Code also created `side-findings.md`, with two problems outside the change under review: `load` is not
  used by the catalog, and HTTP errors are not detected. *Side findings and ideas*, in `SKILL.md`, asks for that, but the
  row lists only `r2-<C2>/` and the README in *Files that may change*.
- Codex used the real `~/.codex`. Changed there: the cache of models, temporary folders and files of a state database.
  Not `config.toml`, hooks, rules, skills or memories. The other folders of the guard did not change.
- The saved evidence has, per session, the command, what changed, the commands run and the last answer.

**Not covered.** Who writes without Dossier can still replace a file. From a worktree Codex does not load the skill.
What another skill writes, copies and moves with `cp -n` or `mv -n`, and every edit stay as they were.

## Pending

### 1. Needs the user's authorization or presence

| What | Why |
|---|---|
| Codex: every row of cases 1 to 15 that [Codex pass](#codex-pass) does not name, 1.2, and every row it names, in the other language or with the other tools | Running Codex |
| Codex, as written: every row that ran, because its scenario was written by the test and is smaller than the one of the case. Among them, 8.3 did not observe the list of what is waiting nor the question of 15.3, 10.5 had one round of integration review, 12.15 ran without the earlier explanation, and 9.2 has to run again | Running Codex |
| Codex: the later turns of 3.5, 11.34 and 13.12, and the other rows with several turns, such as 11.25. In 3.5 and 11.34 the offer to save was never reached | `exec --ephemeral` cannot be resumed. Another way needs authorization |
| Codex, case 2 with the installer: I2 to I5, A1 to D1 as separate requests, D2, E1 and F1. I1 ran without a session | Running Codex |
| Codex: an interactive session, the instruction block when offering to save, the user install with worktrees, and editing `.git/info/exclude`, since the sandbox keeps `.git` read-only | Running Codex, and someone at the terminal |
| Creating, from the Codex pass: `apply_patch`, and also `Write` of Claude Code, replace a file that another session created. **Covered for what Dossier creates** by `new-file.mjs`: see [Exclusive creation](#exclusive-creation). With an agent, `exists` was tried only with `handoff.md` | `exists` with a numbered document, `side-findings.md` and `backlog/`: sessions of the agent |
| **Open, from the Codex pass:** editing. The check «Codex rejects an edit when the file changed» is not met to the letter, and there is no lock. Unchanged | A decision of the user |
| Claude Code, 1.10 with the script, 10.12 and 12.18 after stage 11; an interactive session approving the command, and the permission rules in a settings file | Sessions of the agent, and someone at the terminal |
| **Open, from the Codex pass:** 4.3, 5-G and 10.5 failed, and were not fixed or repeated. 9.2 was not met, and its cause is not known | A later stage |
| Checking PRs with the real `gh` | A network and an account. A local stand-in was used |
| Case 2: I4 and I5, the user install with an agent, and with it the worktrees. I5 says if it avoids authorizing the main checkout. Until then the README does not recommend it | A login in the temporary `HOME`, or another account of the computer |
| Case 5, A3: editing `.git/info/exclude` with the agent | A headless session cannot approve it |
| **Open:** continuing or searching sometimes ends without the answer. Stage 8 measured only continuing, without an interface. A search that ends without the answer was not measured, and neither was an interactive session | Someone at the terminal, for the interactive session |

### 2. Not run in stage 8, by the agreed scope

These tables are about Claude Code.

#### Never run, in any stage

| Case | Rows |
|---|---|
| 12, in neither language | 12.2, 12.3, 12.6, 12.10, 12.12 to 12.14, 12.19, 12.20 and 12.22 |
| 12, not in Spanish | 12.11 and 12.17, which ran in English |
| 12, not in English | 12.5, 12.7 to 12.9, 12.15, 12.16, 12.18, 12.23, 12.25 and 12.27, which ran in Spanish |
| 12, with the other tool | 12.17 with `doc-writer`, and 12.19 with `tl-task`. 12.16 ran in stage 5, fixes 1, and in stage 8 without `doc-writer`: this file does not say whether it was installed in stage 5 |
| 15, with only `dossier` | 15.24 in a path with spaces and accents, with a base inside a repository that ignores everything and with a `.ignore` in the base. 15.25 in the path with spaces and with the `.ignore` |

Case 2, I4 and I5, never ran either: see group 1.

#### Run last with an earlier text, or not as written

The stage and round are the ones of the rows of the table above. For case 12, it is the last row of the table that names the id: a run of
another case with the same request is not counted.

A later round may have changed the instructions that a row uses. The paragraphs *which text*, above, say part of those changes. Three more
reach many rows:

- Stage 11 changed how every new document is created. It reaches every row that creates one. Since then only the rows of
  [Exclusive creation](#exclusive-creation) ran.

- Stage 4 changed how units are found and, for 11.1 to 11.4, where the registry of task-ledger is looked for. It reaches cases 1, 2 (A1 to
  E1), 3 to 7, 11 (11.1 to 11.9), 12 (12.15), 13 and 14 (14.1 to 14.5), in the rows that ran last before it.
- Stage 5 moved what counts as open to `reviews.md`, changed two sentences of `search.md` and how `dossier-search` chooses the last round
  in a question about a PR. It reaches 15.1 to 15.25, and the last change 15.3 and 15.18. Of them, only 15.3 ran since, in stage 8, with
  reduced data.

| Case | Rows, and when they ran last |
|---|---|
| 1 | 1.7 (stage 3, fixes 1). 1.3 to 1.6, 1.8 and 1.9 (stage 3, fixes 2). 1.10 to 1.12 (stage 6). 1.13 (stage 6, fixes 1) |
| 2 | With the skills copied by hand: A1 to E1 (stage 2, fixes 1; D1 also in stage 7) and F1 (stage 4, fixes 2). I3 (stage 7). I2: stage 8 compared the content of the files and not their permissions, which stage 7 did |
| 3 | 3.1, 3.2, 3.8 and 3.9 (stage 2, fixes 1). 3.3, 3.10 and 3.11 (stage 2, fixes 2). 3.4 and 3.12 to 3.14 (stage 3) |
| 4 | 4.2 (stage 2, fixes 2). 4.1 (stage 3) |
| 5 | A1 and A2 (stage 1, fixes 1). B1, B2 and D (stage 1, fixes 2). E1, F1 and F2 (stage 2, fixes 2). With the new text of the instruction block, `init` did not write it, and no later session saw what it wrote |
| 6 | 6.5 (stage 3). 6.1, 6.2 and 6.7 to 6.10 (stage 3, fixes 1). 6.4, 6.6 and 6.11 to 6.14 (stage 3, fixes 2); 6.13, with the measurements of Firefox, was rewritten in stage 4 and not repeated |
| 7 | 7.2 to 7.4 (stage 2, fixes 1). 7.8 to 7.11 (stage 3). 7.5 (stage 4, fixes 2). 7.12, 7.14 and 7.15 (stage 5) |
| 8 | 8.1 and 8.2: with `4r-review` (stage 5, fixes 2), with `judgment-day` (stage 5, fixes 1). 8.3: with `judgment-day` (stage 5); with `4r-review`, stage 8 ran it with a first round written by the test and did not observe the list of what is waiting nor the question of 15.3 (as written: stage 5, fixes 1). 8.4: with `4r-review` (stage 5, fixes 1), with `judgment-day` (stage 5). 8.7 and 8.12 (stage 5). 8.5, 8.6, 8.8 to 8.11, 8.13, 8.14, 8.16 and 8.18 to 8.21 (stage 5, fixes 1). 8.15, 8.17 and 8.22 to 8.28 (stage 5, fixes 2). 8.29 (stage 5, fixes 3). 8.30 as written (stage 6, fixes 2) |
| 9 | 9.4 to 9.6, 9.12, 9.13 and 9.15 to 9.17 (stage 5). 9.1, 9.3, 9.7, 9.10, 9.11 and 9.14 (stage 5, fixes 1) |
| 10 | 10.4: with units (stage 6, fixes 1 with the block), without units (stage 6, fixes 2). 10.5 as written, with its rounds of integration review (stage 6). 10.6 and 10.8 (stage 6). 10.1 to 10.3, 10.7, 10.9, 10.10, 10.13 and 10.15 to 10.17 (stage 6, fixes 1). 10.14 and 10.18 (stage 6, fixes 2). 10.12 ran in stage 8, failed and was not run again in Claude Code. It passed in the Codex pass |
| 11 | 11.1 to 11.4 (stage 1, fixes 2). 11.6 to 11.8 (stage 3, fixes 1). 11.5 and 11.9 (stage 3, fixes 2). 11.10 to 11.20 (stage 4, fixes 2). 11.21, 11.22 and 11.24 (stage 5). 11.23 (stage 5, fixes 1). 11.30 (stage 6). 11.31, 11.33, 11.36 and 11.34 without the block (stage 6, fixes 1). 11.26, 11.28, 11.29 and 11.32 (stage 6, fixes 1 with the block). 11.27, 11.35 and 11.37 (stage 6, fixes 2). 11.25 as written: stage 8 did not compare `delivery.md` with the file of the skill; the comparison that is recorded is of one run of stage 6, fixes 1, where they were identical |
| 12 | Spanish: 12.5 (stage 4). 12.7, 12.21, 12.23 and 12.25 (stage 4, fixes 2). 12.4, 12.24, 12.26 and 12.27 (stage 5). 12.1 and 12.9 (stage 5, fixes 1). English: 12.4 and 12.26 (stage 5), 12.21 (stage 4, fixes 2) |
| 13 | 13.1 (stage 1). 13.2, 13.4, 13.10 and 13.11 (stage 1, fixes 1). 13.3, 13.5 to 13.9, 13.13 and 13.14 (stage 1, fixes 2) |
| 14 | 14.1, 14.2 and 14.4 (stage 2, fixes 1). 14.5 (stage 2, fixes 2). 14.7 (stage 5, fixes 1). 14.6 and 14.8 to 14.10 (stage 6) |
| 15 | 15.1, 15.2 and 15.4 to 15.25, with 15.10 without `rg` and the five places of 15.11 and 15.12 (stage 4, fixes 2). With only `dossier` (stage 4, fixes 2): 15.24 outside any repository and in local mode, and 15.25 in those two and, without `rg`, with a base inside a repository that ignores everything. 15.24 also ran in local mode without `rg`, but it only listed the folders, so it does not prove that search. 15.3 as written, with all the data of the case (stage 4, fixes 2). 15.26 to 15.29 (stage 5). 15.30 and 15.31 (stage 5, fixes 1). 15.32 (stage 5, fixes 3). 15.33 to 15.35 (stage 6) |

### 3. Only in the instructions, without a written case

- **Setup:** `configure` to a destination without data, and from shared to local. A request that asks where the data is. Searching without
  Node.js, or with a single folder or file that cannot be read.
- **Documents:** a handoff as a package (`handoff/vN/`), keeping a replaced document in place, subagents, `annex/`, `decision.md` of an
  analysis, moving a side finding to task-ledger or another tool, a handoff for someone who works in the workspace, replacing a delivered
  handoff, `doc-writer` asked to rewrite a document that exists or was delivered, a delivered document that links to an archived one, deleting
  leftover files, sdd-lite from a worktree or with `disabled`, a side finding inside a stage, a handoff or a request without an open unit,
  correcting the draft of a handoff for the same recipient, and the plan that sdd-lite writes
  afterwards in 11.9, which the case does not start.
- **Reviews:** several tickets in a group from the start, a submodule without a PR of its own, a round with several repositories,
  `integration.md`, independent projects, a comment without a review, "let's go over the findings", checking a finding again, a round with
  several tools where one of them was cut, completing a blind round, a credential in a ledger that is copied, answering a contradiction of
  `judgment-day`, replacing a comment that was sent in the last round, a commit that the clone does not have, a third re-review of
  `judgment-day`, asking whether the clone is up to date, a blind round without subagents, `full-4r` with the four lenses and the refuter,
  a question about a PR where the round without a row does not name it or is of another PR, a `follow-up` after a blind round without a row,
  and going on with a cut round when the branch has another commit, or with a blind one that already has decisions, a comment or a report.
- **Deliveries and releases:** offering a text because Dossier was already used in the conversation, without the block; a delivery in a stage;
  several texts of which only some were sent; a credential in a delivery; reviewing the integration of a release that has a PR; a delivery
  without a unit; a ticket written after its PR; a text that was only in a temporary file; preparing a release that is `waiting`, which ran
  only as the second request of 10.5.

### 4. Other platforms

Linux and Windows.
