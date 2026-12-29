# Reviews

How to keep a review of code: its rounds, what was decided about the findings, and what is sent to the author. Also how to
list what is waiting and close several units. Names, states and links are in `structure.md`.

- [Prepare the round](#prepare-the-round)
- [Type of round](#type-of-round)
- [Run the review](#run-the-review)
- [Save the round](#save-the-round)
- [After the review](#after-the-review)
- [Several PRs, repositories or tickets](#several-prs-repositories-or-tickets)
- [Open findings](#open-findings)
- [What is waiting, and closing several](#what-is-waiting-and-closing-several)

You prepare the round and record its result. **The review skill reviews:** it decides the findings, their severity and the
verdict, with its own method.

```text
reviews/<unit>/
├── README.md              verdict in force and table of rounds
├── context.md             optional: the ticket and its description, common to the rounds
├── side-findings.md       optional
├── r1-<commit>/
│   ├── ledger.md          original result of the skill
│   ├── work/              answers of the reviewer agents
│   ├── decision.md        optional: what was kept, adjusted, discarded or postponed
│   ├── review.md          optional: report to share
│   └── pr-comments.md     optional: comment for the PR
└── r2-<commit>/
    └── comparison.md      what happened with the earlier findings, if the original result does not say it
```

## Prepare the round

A round is one moment of review of one state of the code. **Another review is another round,** even of the same commit.
Several tools in the same request share the round. Asked for at different times, or the same tool twice, they are different
rounds.

1. **Find the unit without reading what was found.** This shows only the tickets, the branches and, of each round, its PR and
   commit. Until you know that the round is not blind, do not open the README or the rounds, or search their text:

   ```sh
   rg -uu --heading -o -g README.md -g '!{work,annex,old}/' '^(status|ticket|branch):.*|^\| *r[0-9]+ *\|[^|]*\|[^|]*\|' "<data>/reviews"
   ```

   Run it as `search.md` says. If there is no unit, open one. If there is, list its file names with `ls -R "<unit>"`: they
   show which rounds have an original result, and whether one was [cut](#a-round-that-was-cut).
2. Decide if this is another round of the same change or [another PR](#several-prs-repositories-or-tickets).
3. Get [the commit to review](#the-commit) and choose the [type of round](#type-of-round).
4. Create its folder, as *Numbers* in `structure.md` says. Do not start the review in the same step.
5. Say in one line the destination, the commit and the tool, and go on. If the user did not name a tool, use the one that
   would be used without Dossier.

Except in a blind round, the README has the row of the round, `open`, before the review starts.

### The commit

The last one that this clone has of what the user asked for. Bring nothing and query nothing, not even the branch or the last
commit of the PR. If the README, the branches and the commits of the clone do not make clear which branch the PR has, ask the
user.

When you say the commit, say also that the clone can be behind the PR. **If the user says that there are corrections and the
clone has no commit after the last round, ask before creating the round:** the user updates the clone, or accepts reviewing
what is there. Only if the user expressly asks whether the clone is up to date with the PR, compare it with
`gh pr view <n> --repo <repository> --json headRefOid`.

### The last round

The highest `rN` **folder** of its numbering, which is the root of the unit or its subunit, **also if it has no row in
`Rounds`:** a blind round gets its row at the end. **Before writing in a round, a decision included, or saying what is open, list
the folders with `ls -R "<unit>"`.** A search of files is not enough: a round that has just started is an empty folder, and it
does not show it. If the last one has an original result but no row, or it is a blind one without `comparison.md`, its findings
count too: say so, and complete the README and the comparison when you are going to write in the unit. If this session saw another
one open that round, leave it to them instead.

If what you are going to write is another round, do not write the comparison of the one before: add only its row, in a blind
round after the new original result is saved, and compare its findings in the `comparison.md` of the new round.

**While you are doing a round, a later one belongs to another session, which can still be on it.** Add neither its row nor its
files, do not mark it as cut, and say that it is there.

If the last round has no original result yet, someone can be reviewing there. Say so, and ask before writing a decision, a
comment or a report in it. If that round is blind, say in the question that writing there means that its review can no longer be
completed. If the user says that nobody is, it goes there: it is still the last one.

## Type of round

It is `initial` if no earlier round of its numbering has an original result that is not `INCOMPLETE`. If there is one, compare
the commit with the one of the last that has it. It does not matter if that round was of another PR that this one continues,
or of the branch before it had a PR.

| Situation | Type |
|---|---|
| There are new commits | `follow-up`, also if the whole PR is reviewed after a rebase |
| It is the same commit | `blind` |
| The user asked for one: "blind", "from scratch", "a second opinion", or "check the corrections" | The one that was asked for |
| What changed cannot be known, as in a round without a commit | Ask |

**Follow-up.** It checks the previous findings and reviews what changed since the last reviewed commit.

- Give the skill that range and, only to read, the original results with findings [to follow](#open-findings) and the
  decisions about them. What was discarded is not raised again, unless the new code changes it.
- If the last reviewed commit is not an ancestor of the new one, as after a rebase, or this clone does not have it, what
  changed cannot be calculated: say which of the two it is, propose reviewing the whole PR and **wait** for the answer, before
  creating the round.
- If the skill does not admit another re-review, as `judgment-day` after two, say so and propose a new complete review.

**Blind.** Who reviews does not get earlier findings, comments or decisions.

- If you have not read them in this session, review here. Do not open them until the original result is saved.
- If you have, launch a subagent with a clean context to run the skill. Give it the target, the commit, the skill and the
  destination, with the names of [Run the review](#run-the-review), and nothing about what was found. Tell it to open nothing
  else of the unit.
- Without subagents, say so before creating the folder, and suggest a new session. Give the user the request to paste there:
  the path of the unit, the commit and that it is a blind round.

**After either of them, no earlier finding is left without an answer.** Compare the new original result with everything that
was [to follow](#open-findings). If it does not say what happened with some of them, write it in `comparison.md` of the new
round. In a blind round, write it always: what is in both, only in this one and only before. For each earlier finding, say if
it is resolved, with the evidence in the code, still open, or still not verified or confirmed, and what had been decided about
it. One that did not appear again is not resolved. Its state is what you checked, and not a result of the skill: do not add
it to the original.

### A round that was cut

One without an original result, or with an `INCOMPLETE` one of `judgment-day`, was not a review: it does not count to choose
the type or the range. Another session can still be working on it. Never delete it, and do not write in it for another review:
that one takes the next number. Say that it is there.

- **Complete it** only if the user asks to go on with it and all of this is true: it is [the last round](#the-last-round), the
  commit is the same, it has no original result, not even an `INCOMPLETE` one, and, if it is blind, its folder has no
  decisions, comment or report. Do it in its folder, with its type, without changing what is there: an answer that has to be
  repeated is another file, such as `judge-a-2.md`. **Otherwise, unless this session opened it and is still doing it, do not go
  on with its review:** write no result in it, say why, and propose another round. A decision, a comment or a report follow
  [The last round](#the-last-round).
- With several tools, a round where at least one gave its result is not cut: it counts, with the value of each tool in its
  row, `-` for the one that is missing or `INCOMPLETE`, and the `Log` says which.
- In `Rounds`, it is marked after the commit, `266 @ 01ddfe2 (cut)`, with `-` in `Verdict` and in `Open severe`. It stays
  `open`, until there is another round, and the `Log` says what is missing. If it has no row, as when a session ends in the
  middle of a blind round, add it when you update the README.

## Run the review

Tell the skill, as already decided so that it does not ask, the paths of **the new round**. Never give it a path of an earlier
round to write in.

| Tool | Original result | With several tools in the round |
|---|---|---|
| `4r-review` | `ledger.md`, written by the skill | `ledger-4r.md` and `work/4r/` |
| `judgment-day` | `ledger.md`, written by the skill | `ledger-jd.md` and `work/jd/` |
| `standard-code-review` | `review-standard.md`: it only gives a report, and you save it | The same, and `work/standard/` |
| Another one | `ledger.md` if it writes its own ledger to the path you give. Otherwise `review-<tool>.md`, with its report | `ledger-<tool>.md` or `review-<tool>.md`, and `work/<tool>/` |
| None: you review, without a skill | `review-agent.md` | The same, and `work/agent/` |

- **If a tool ends without a ledger,** do not make one: save its answer in `review-<tool>.md`. `4r-review` does it with a
  `trivial` change, in `review-4r.md`.
- **Save a report exactly as it was given in the chat.** The only difference allowed with an original, a ledger or an answer
  in `work/` is a credential: *Permissions* in `SKILL.md` says what goes in its place. Ask the skill for the same in what it
  writes, and warn the user.
- `work/` has the answer of each reviewer agent as it came, without prompts or diffs, saved as soon as it arrives. One file
  each, with the name of its part: `risk.md`, `refuter.md`, `judge-a.md`. If no agent took part, there is no `work/`.
- `review.md` is only the report to share, never an original result.
- If the review is interrupted, keep what there is and update the README: it is [a round that was cut](#a-round-that-was-cut).

**When it ends, check where the result is.** It has to be in the new round and not in an earlier one, and the review must not
have left a file in the project: look at `git status --short` and at the usual place of the skill, such as `docs/reviews/`,
that Git can ignore. If the original is in another place, copy it to the round with `cp -n`. If it has a credential, write
the copy with the replacement instead. Do not move, change or delete that one, and say where it is.

**If the review ended without Dossier** and the user asks to save it now, save its original in the same way: the ledger that
the skill already wrote, or what this conversation still has. The commit is the one it gives. In a unit that already has
rounds, its type is `blind` if it did not get the earlier findings. Say what is missing. Do not reconstruct it or review
again.

## Save the round

In the README, `Rounds` goes after `Next step`, with one row for each round:

```markdown
| Round | Date | PR @ commit | Tool | Type | Status | Verdict | Open severe |
|---|---|---|---|---|---|---|---:|
| r1 | 2026-12-02 | 266 @ 511c80f | 4r | initial | closed | fail | 1 |
| r2 | 2026-12-17 | 266 @ 01ddfe2 | 4r, jd | follow-up | open | 4r: pass · jd: pass_with_warnings | 4r: 0 · jd: 0 |
```

- **`PR @ commit`.** Without a PR, the branch: `fix-login @ 511c80f`. Without a commit, `fix-login @ wip`. If the round covers
  another repository, or a submodule, name them all, with its PR if it has one: `266 @ 511c80f · plugin 31 @ ca70e7d`. The
  commit of the folder is the one of the project.
- **`Tool`.** The short name: `4r`, `jd`, `standard`, `agent`, or the one of the skill.
- **`Status`.** `open` while decisions or requested texts are missing. `closed` when the comment is ready, when the user ends
  the round or when another one is opened.
- **`Verdict` and `Open severe`** are copied from the ledger of the tool, with its own words, and a later decision does not
  change them. If the tool does not give one, `-`: do not deduce it or count it yourself. `standard-code-review` and a
  review of your own give neither. A joint verdict, if the user defines one, goes in `Summary`.

`Summary` has the verdict in force and what matters of the open findings. The unit is `waiting`, and **`Next step` is of the
user:** to decide about the findings, although the author is who has to correct them. It is of the author only when the user
says so, or says that the comment was sent.

Then give the verdict, the TL;DR, the main findings and the path, and **leave the conversation open.** Do not start going
over the findings.

## After the review

| Request | What to do |
|---|---|
| "Check number 3 again" | Go back to the code and say, with evidence, if you keep it, adjust it or discard it. Record it |
| "Drop number 5, it is on purpose" | Record it as discarded, with the reason |
| "Let's go over the findings" | One at a time, with a recommendation |
| "Write the comment" | Write `pr-comments.md` and show it. Do not publish it |
| "Write a report to share" | Write `review.md` |

**Original results and `work/` never change,** not even to correct an error or a status. What the user answers to a question
of the skill after its ledger is saved is also a decision. The rest of the files of a round can change while it is [the last
round](#the-last-round), whatever its PR, and even if it is `closed`. **Once there is a later one, nothing in its folder is
edited, added or moved:** a decision about an old finding, a new comment or a new report go in the last round. The only
exception is a round that this session opened and has not finished: it always saves in it its original result, its `work/`,
its row and its `comparison.md`, even if another session opened a later one meanwhile.

- **`decision.md`.** Create it with the first decision, with one row for each finding: finding, decision (`kept`, `adjusted`,
  `discarded` or `postponed`) and reason. Do not add rows for what nobody decided.
- **To cite a finding** in the documents of the unit, give its round and link the original with its identifier:
  `r2 · [R4-001](ledger.md)`. If it has none, link its section. Do not invent one.
- **`pr-comments.md`.** Two sections, each complete without the other: a general message, and the comments by file and line.
  Brief, in the tone of a suggestion, without praise or icons. Leave out what was discarded. If it includes findings the user
  has not gone over, say in the chat which ones.
- **`review.md`.** What was reviewed, what was found, its impact and evidence, and what is left to resolve.
- **These two leave the workspace:** they follow *It has to be understood by itself* in `outputs.md`, for someone without the
  workspace, and do not name the tools either. If the user says that one was sent, it is a delivered document: record it in
  the README, and replace it as *Replace a document* in `analysis.md` says, only in the last round.

**A comment without a review.** If the user asks to save a comment about someone else's PR that was not reviewed, it is a
`pr-comments.md` beside the README of its unit, without a round or a verdict.

## Several PRs, repositories or tickets

| Case | Where it goes |
|---|---|
| One ticket with one PR | The rounds go in the root of the unit |
| Another PR goes on with the corrections of the same change | It continues the numbering of the rounds |
| Several independent PRs, known from the start | One subunit for each PR, `pr-<n>/`, with its README and its rounds |
| Another independent PR appears later | The rounds that exist stay in the root, and the new PR goes in `pr-<n>/`. Nothing is moved |
| A PR of the project and one of a submodule | Sibling subunits, `pr-266/` and `plugin-pr-32/`, each with its rounds and the commit of its own repository. If the one of the project already has rounds in the root, they stay there |
| The submodule has no PR of its own | Its commit goes in the round of the project |
| Independent projects | One unit in the workspace of each one, linked |
| Several tickets of the same initiative | `reviews/group-<slug>/<ticket>/`, with a README of the group |
| The PRs of the stages of an analysis | In `reviews/`, linked both ways with the stage |

- **The number does not identify a PR:** the repository does too. The same number in another repository is another PR, with
  its own subunit. The repository of the project is `project.repository`, in `workspace.yaml`. The one of a submodule is its
  URL in `.gitmodules`, normalized as `setup.md` says for a remote. If it is relative, such as `../shop-plugin.git`, it
  starts from the remote of the project. Write that repository in `Summary` of the subunit, or of the unit if there is none,
  such as "Repository: `github.com/company/shop-plugin`".
- With subunits, each README has its own `Rounds`. The main one summarizes them and links them in `Files`.
- **Validated together.** If it was checked that several PRs work together, the result goes in the main README, with all the
  commits. Add `integration.md` only if it needs detail. If one of the commits changes, it is no longer valid: say so there.
- **Submodules** are recognized with Git and `.gitmodules`. Do not initialize or update them.
- **A group** does not contain other groups and does not count as a review: it is not in the list of what is waiting. Each
  unit is in only one place. The README of the group has the state of its units together, and it is `done` when all of them
  are.
- **Move or regroup units** only on request and after a confirmation that shows origin, destination, repeated names and the
  links it affects. What is inside closed rounds is not edited.

## Open findings

A finding of any round is open **until a later original result or a `comparison.md` gives it as resolved, or a decision
discards it,** whatever the status of its unit. A later round that does not name it does not close it.

Go back from [the last round](#the-last-round): its original result, its `comparison.md` and its `decision.md`. If they do
not say what happened with everything that was to follow before, if there is no `comparison.md` or if the round was cut, read
the previous one too. Read also any round whose findings the later ones do not name, as when two were made at the same time.
The same defect can have another identifier in each round: it counts once.

- **A decision holds in the later rounds** for the same finding, while the new code does not change it. Say which round it
  comes from. What was postponed is still open: say that it was postponed. If there is no decision about a finding, say that
  too.
- The original result is never corrected, so a decision, or an entry of `Log` after it, rules over the status it gives.
- **To follow** is what is open and also what a tool gives as `fixed`, corrected but not verified, or `suspect`, reported but
  not confirmed. These two are not open and are not counted as such, but name them apart, and give them to the next round,
  until one verifies, confirms or refutes them, or a decision discards them. One that is confirmed is open.
- What a tool only informs of, such as an `info` row or a note, is neither open nor to follow.

## What is waiting, and closing several

| Request | What to do |
|---|---|
| "What is waiting?" | Show the list, without boxes or a proposal. It only informs |
| "Let's see the pending reviews", or the pending releases | Show the list, propose which ones to close and **wait** |
| "Close the ones that are merged" | Check the PRs and close every review in `waiting` with all of them merged, without showing the list first. Also the ones that would be left unmarked, such as with a finding postponed: the user already chose |

**The list** has the units in `waiting`, of the category that was asked for or of all of them, with what each one is missing:

> **Reviews waiting**
> 1. [x] **APP-120** · PR 266 merged · 2 findings without a decision, one of them severe
> 2. [ ] **APP-131** · PR 270 merged · one finding postponed
> 3. [ ] **APP-140** · PR 281 open
> 4. [ ] **APP-152** · the PR could not be checked
>
> I propose closing number 1. Say "go ahead", the numbers you want or "all".

1. List them by state, as `search.md` says. A subunit goes inside its main unit, and the units of a group, one by one.
2. Of each one, read the README and, if it has `Rounds`, its [open findings](#open-findings). A `Next step` that sounds finished
   does not mean that there are none.
3. Check the state of the PRs of its rounds, each one in [its repository](#several-prs-repositories-or-tickets):

   ```sh
   gh pr view 266 --repo github.com/company/shop-web --json state
   ```

   Always with `--repo`. If it cannot be checked, because `gh` is missing, there is no access or it fails, say so and go on:
   it does not prevent closing. Do not look for the state in another way.
4. Mark a review if all its PRs are merged, and a release if it was published, as long as nothing was noted for later. A
   finding without a decision does not prevent it, but show it. One postponed, or a task of the user in `Next step` other
   than going over the findings or closing it, leaves it unmarked. In a review, so does not having a PR, one that was closed
   without merging, or one that could not be checked: say which. If none is marked, do not propose closing any.
5. A release was published if the user said so, or if the clone has the proof of the project, as *The publication* in `outputs.md`
   says. Say which of the two. Without it, leave the release unmarked and say that its publication is not recorded. The PRs of its
   rounds are shown, but they do not decide it.

**The answer.** "Go ahead" closes the marked ones. The numbers, or "all", close the ones chosen even if they are missing
something. Do not ask again, and touch no other unit.

Close each one as *Close a unit* in `SKILL.md` says. In `Rounds`, its open round becomes `closed`. The `Log` says what was
left unresolved, which in one with `Rounds` are its [open findings](#open-findings) and, apart, what is still to follow:
"closed by decision of the user, with the PR open and one finding postponed". In the answer, name the ones that were closed
and, if the request was about the merged ones, the ones that were not, with the reason.
