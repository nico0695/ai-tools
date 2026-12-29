---
name: dossier-search
description: |
  Search the work saved with Dossier and answer questions about it: what was investigated, decided or discarded, and
  what is pending or waits for the user, in this project, in others or in all the known ones. Read-only. Use when the
  user asks to find something in the saved analyses, reviews, releases or ideas, or asks about a saved unit without
  working on it. Triggers include "search for cache in the saved analyses", "what is waiting for my answer in shop?",
  "why did we discard that option?", "what was left open in the last round of PR 266?", "buscá caché en los análisis
  guardados", "¿qué espera mi respuesta en shop?", "¿por qué descartamos esa opción?", "¿dónde investigamos este
  error?". Do not trigger to search the code, or to show or change a task-ledger task or an sdd-lite change. To save,
  continue or close work, or to list what is waiting ("what is waiting?", "veamos las reviews pendientes"), use dossier.
---

# dossier-search

Find what was saved and answer with it, reading as little as possible.

**Read-only.** Change no file, anywhere: no edits, no notes, no temporary files, no output sent to a file. Looking at a
unit does not reopen it or change its dates. If something saved is wrong, say so and leave it. If the request also asks to
write, that part belongs to the `dossier` skill.

If it is not clear that the user means the saved work, as in "did we look into this before?", offer the search once and
run nothing. A question about what was decided or discarded, such as "what did we decide about the cache?", is clear: search.

## Locate the data

Run the script of the `dossier` skill, which is installed beside this one, from the user's project:

```sh
node <this skill's folder>/../dossier/scripts/status.mjs [--known]
```

Add `--known` if the request names another project, asks for all of them or reaches one linked from a unit. It answers in
JSON:

- `data.path` is the data folder of the current project, `<data>` from here on. Search there and nowhere else. A folder from
  before Dossier is not saved work.
- If `state` is not `ready` or `partial`, or if Node.js is missing, follow *Locate the data first* in
  `../dossier/SKILL.md`. A search in other projects can go on, because it does not need the data of this one.

## Scope

| | By default | On request |
|---|---|---|
| Project | The current one | The ones the user names, the ones linked from a unit, or all |
| Category | All: `analyses/`, `reviews/`, `releases/`, `backlog/` | One or several |
| Depth | The minimum that answers | Every mention |

- **Another project:** its entry in `known`, by `id`, by `repository` or by the `name` in its `workspace.yaml`. Do not look
  for it on the disk. A link such as `payments:analyses/retry-policy` starts with the `id`.
- **All:** the entries of `known`, and nothing else. They are already unique: do not search other paths that lead to the same
  data. If the current project is not among them, as in local mode, say that it was not searched.
- **`known` is incomplete** if an entry has no `id`, or if `problems` says that `config.yaml` is not valid or that the base
  folder cannot be read. Then do not say that a project does not exist, and do not take its path from anywhere else: say what
  could not be read, with its path, and that it was not searched.
- A question about a unit already identified in the conversation is only about that unit.
- **Changes of sdd-lite** are not saved work. If the user asks for them too, read them as *Other tools* of
  `../dossier/SKILL.md` says, only to answer: nothing is written about them here. Never leave them out without saying so.

## Search

Before the first search, read `../dossier/references/search.md`: how to run these commands without missing files, also
when there is no `rg`.

Go one step at a time and stop when the question is answered. The minimum is about what you read, not about where you search.

1. **Names and metadata.** Folder names, and these lines of every README, subunits included:

   ```sh
   rg -uu --heading -n -g README.md -g '!{work,annex,old}/' '^# |^(status|created|updated|ticket|branch|base|main|related|tags):|^\| *r[0-9]' "<data>"
   rg -uu --heading -n -A 2 -g README.md -g '!{work,annex,old}/' '^## Next step' "<data>"
   ```

   The rows that start with `| r` are the rounds of a review, with their date, PR and commit.
2. **The README of what matches:** `Summary`, `Next step` and, if they help, `Rounds`, `Files` and `Log`. Then the documents
   it gives as current.
3. **The text of everything.** Always in a search by topic, even if the name of a unit already matches: others may deal with it
   only in their documents. In the rest, if the previous steps were not enough.

   ```sh
   rg -uu --heading -n -i -g '!{work,annex,old}/' 'cach(e|é|É)' "<data>"
   ```

   Before using a match, check in `Files` and `Log` of the README of its unit whether that document is current. One that was
   replaced can still be in its place.
4. **Raw, annexed and archived material,** `work/`, `annex/` and `old/`, only if the answer is still missing or if every
   mention was asked for. Otherwise, say in one line that it was left out.

- **If the user names a category, every command goes on its folder,** `"<data>/analyses"`, and not on `<data>`. "The saved analyses"
  is only `analyses/`. The folder may not exist yet.

What a name, a field or a state means is in `../dossier/references/structure.md`. Read it only if you need it.

## Frequent questions

| Question | How to answer it |
|---|---|
| What waits for my answer? | Units and subunits in `waiting` whose `Next step` is up to the user. `Next step` decides it: do not add what you deduce from other files. The ones that wait for someone else are not part of the answer: at most, name them in one line. A `group-<slug>` is not counted apart from its units |
| What is pending? | The `Next step` of every unit that is not `done`. Also, **in every unit, `done` ones included**, what its `Next step` gives as unresolved and the side findings with `Status: pending` in `side-findings.md`, and the open findings of every review, as below. The open ideas, `- [ ]` in `backlog/`, go apart |
| What was decided about this, or why was it discarded? | `Summary`, `Log` and the current document of the unit, `decision.md`, and `backlog/` for an idea. Also `PROJECT.md`, in the root of the data: it has the decisions in force in the whole project. Give the reason that is written. If there is none, say so: do not deduce it |
| What was left open in the last round? | See below |
| Where did we investigate this? | All the text, in the four categories. A unit may have no ticket |

**The last round of a review.** Find the unit by the `Rounds` table of the READMEs, by ticket, by branch or by a `pr-<n>`
folder. The last round is the highest `rN`, by its folder and not only by the table, also inside `releases/`. **If the question
names a PR, it is the highest one whose row in `Rounds` names that PR:** another PR may go on with the same numbering. A later
folder without a row counts too: take its PR from its original result, and say that its row is missing. Answer also with its
findings, unless it is of another PR: then only name it. If the result does not name the PR, say that too. `r10` comes after
`r2`.

- What counts as open, and in which rounds to look for it, is in *Open findings* of `../dossier/references/reviews.md`. Read that
  section before answering. If the question names a PR and a later round, of another one, resolved something, say so.
- The same PR number in another repository, such as `plugin-pr-266`, is another PR. Answer about the one that was asked. If
  the request does not tell them apart, answer about the one of the project and mention the other.

## Tasks of task-ledger

Search them only if the user asks for the tasks too. They are not Dossier's: only read them.

- The registry is in the path that `task-ledger` has under `integrations` in `.local/workspace/checkout.yaml` of the main
  checkout, or else in the ones that *Other tools* gives in `../dossier/references/setup.md`. With `task-ledger: shared` in
  `<data>/workspace.yaml`, it is also `task-ledger/` beside the data folder, which is how to reach the one of another project.
  With `disabled`, do not look: say so.
- It can be behind a link. Get the real path of each candidate, with `realpath`, and search there. Two that lead to the same
  folder are one registry. If they are different, search both and say which one each task comes from.
- Search open and closed tasks, with the same rules and `-g task.md`, in `"<registry>/tasks"`. Give the id, the title and the
  `status` of each task.
- If there is no registry, or the one of another project is not shared, say so and answer with the rest.

## Answer

In the user's language, the answer first. A message without a tool call ends the turn, so it has to carry the whole answer:
if you say what you are doing, do it in the same message as the next command.
Answer what was asked. Something else that you saw and matters goes in one line at the end, or not at all. For each result:

- the unit, its state and who goes on, if there is something left to do
- what was found, and whether it is current or historical: an archived or replaced document, an earlier round, a discarded option
- the source, as a path from the data folder, with the `id` of the project in front if there is more than one:
  `payments:analyses/retry-policy/README.md`

**Each unit appears once,** with its best source, even if several of its files match. If every mention was asked for, also once,
with all its files. A subunit goes inside its main unit.

If nothing was found, say where you searched, with which terms and what was left out.
