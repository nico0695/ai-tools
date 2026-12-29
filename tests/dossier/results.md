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

## Pending

| What | Why |
|---|---|
| Cases 5, 11 and 13 in Codex, and whether Codex can write in the base folder | Needs the user's authorization |
| `configure` to a destination without data, and from shared to local | Only written in `setup.md` |
| Case 5, A3: editing `.git/info/exclude` with the agent | A headless session cannot approve it |
| Case 11: the review skills and `commit-closer` | Stages 5 and 6 |
| Case 11, 11.9: the plan written afterwards by sdd-lite | Not run. The case does not start sdd-lite |
| Case 1 with `delivery.md` | Stage 6 |
| A handoff as a package (`handoff/vN/`), keeping a replaced document in place, subagents, `annex/`, `decision.md`, and moving a side finding to task-ledger or another tool | Only in the instructions, without a run |
| A handoff for someone who works in the workspace, replacing a delivered handoff, `doc-writer` asked to rewrite a document that exists or was delivered, a delivered document that links to an archived one, deleting leftover files, sdd-lite from a worktree or with `disabled`, a side finding inside a stage, a handoff or a request without an open unit, correcting the draft of a handoff for the same recipient | Only in the instructions, without a run |
| A formal analysis that nobody asked to save | Written as 3.5 and 3.6. They run in stage 8 |
| Cases 1, 2, 3, 4, 5, 6, 7, 12, 14 and 15 in Codex, and whether it protects a file that changed before an edit, or that already exists when creating it | Needs the user's authorization. If it does not, a save script with a lock has to be evaluated |
| Continuing ends sometimes without the summary, and a search without the answer | It is measured again in stage 8, also in an interactive session |
| Case 3: 3.5 to 3.7. Case 7: 7.1, 7.6 and 7.7 | Only written. They run in stage 8 |
| Case 15 with reviews and deliveries made by the tools | The reviews of stage 4 are examples written by the test. It is repeated in stages 5 and 6 |
| Searching without Node.js, with a single folder or file that cannot be read, or in a blind round with `comparison.md` | Only in the instructions, without a run |
| Cases 1, 2 (A1 to E1), 3 to 7, 11 (11.1 to 11.9), 13 and 14 with the changes of stage 4: how units are found and, in 11.1 to 11.4, where the registry of task-ledger is looked for | They run in stage 8 |
| Case 6, 6.13 with the measurements of Firefox | Rewritten in stage 4 and not repeated |
| Case 12, except 12.4 and 12.21, and 12.5, 12.7, 12.8, 12.15 and 12.23 to 12.25 in Spanish | Only written. It runs in stage 8 |
| Two sessions that create the same document, and going over what is waiting to close several units | Only in the instructions, without a run. The list comes with stage 5 |
| Case 2, comparing with the installer | Stage 7 |
| Case 14, two rounds created at the same time | Stage 5 |
