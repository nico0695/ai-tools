---
name: dossier
description: |
  Keep a project's analyses, code reviews, releases and pending ideas in a private workspace outside the
  repository, shared by every clone. Use when the user asks to save work there, leave it ready for another
  session, continue or close a saved unit, review code and save the review, prepare its PR comment, its handoff
  or a request to another project, save a PR text or a changelog, record a publication, note an idea, see what
  is waiting, or set up, check, repair or reconfigure the workspace. Triggers: "dossier init", "save it in the
  dossier", "leave it ready to resume", "continue with APP-120", "close APP-131", "guardalo en el dossier", "dejalo listo para retomar",
  "continuemos con APP-120", "armá el traspaso", "revisá el PR 266 y guardalo", "anotá esta idea",
  "cerrá APP-131", "veamos las reviews pendientes".
  Do not trigger to write a document called a dossier, to run a review nobody asked to save, to search code,
  or for task-ledger tasks and sdd-lite changes. Searching saved work belongs to dossier-search.
---

# dossier

Organize and keep the work that does not go into the repository. The user decides what is saved, where and
how to continue. You propose, write the files and report. Other skills review, write deliveries and implement.

## Locate the data first

Before reading or writing in the workspace, run the script in this skill's folder from the user's project:

```sh
node <this skill's folder>/scripts/status.mjs
```

It only reads, and it answers in JSON. Tell the user the result in plain words. Use `data.path` as the data
folder: never guess it and never look for it by walking folders. If you did not read `PROJECT.md` in this session,
read it there before working, if it exists: it has the project context.

| `state` | What to do |
|---|---|
| `ready` | Go on |
| `partial` | Go on. Mention an optional problem only if it matters for the request |
| `blocked` | Do not write. Explain the blocking problem and offer `doctor`. Reading is fine only if `data.readable` is true and the identity is not in question |
| `not-initialized` | Offer `init`. Do not create loose folders. Once the clone is connected, do what the user had asked for, without asking again |

**The unit goes before the code.** If the user asks to save work that is still to be done, such as an analysis, do not
read or search the code of the project until the README of its unit exists, not even to prepare a plan or in the same
step as this script. The request is enough to write it. See [Open a unit](#open-a-unit).

If Node.js is missing, say so and offer to read from a path the user gives. Do not write, because the
destination cannot be verified.

## When to act

Act on a clear intention within this scope, in the user's own words or by naming the skill. If in doubt and
Dossier could help, suggest it once without running anything. Otherwise leave the request to the agent or to
the tool it belongs to.

| Request | Result |
|---|---|
| Continue, save, close or list saved work, also "what is waiting?", or leave it ready for another session | Act |
| "Save it", right after a review or an analysis | Act |
| Hand off the work of a unit, ask another project for a change that comes from it, or note an idea for later | Act |
| Save the text of a delivery or a changelog, or say that a text of a unit was sent or that a version was published | Act |
| Write a PR description, a ticket or a message, without asking to save it | Stay out of the writing. When it ends, `references/outputs.md` says if it is offered for saving |
| Prepare a version in the dossier, or write a changelog | *Releases* in `references/outputs.md` says what to do and if saving is offered |
| Search what was saved, or only ask about a unit, without working on it | `dossier-search` |
| "Did we look into this before?", with no clear source | Offer once to search the workspace |
| Review code and save it, or review it again in a conversation that is already working on its unit | Act: prepare the round and let the review skill review |
| Review a PR, without asking to save it | Stay out of the review. Its result can be offered for saving when it ends |
| Write a document, even if it is called a dossier | A writing skill |
| A `TL-NNN` task or an sdd-lite change | That tool |
| Find something in the code, or "do not use the workspace" | Stay out |

An existing workspace, context already read or a loose word are not enough to act.
**Being active does not authorize writing.**

## Permissions

| Destination | What it takes |
|---|---|
| Workspace of the current project | The request to save, or an authorization still in force. In a unit that already exists, the request to work on it is enough |
| Another clone | Ask for authorization if there is none |
| Another project | An explicit request. Permission to read it does not allow changing it. Take its path from `status.mjs --known`, or ask for it if it is not there |
| Unclear | Ask before writing |

- A request to save is enough: do not ask for confirmation again. The same goes for any authorization given.
- If nobody asked and the work deserves to be resumed, say that it is not saved and propose saving it, once and with
  the path. Without an answer, write nothing.
- In searches, explanations and tasks that have nothing to do with the workspace, say nothing about saving.
- After saving, give the path. If a requested save failed or was not done, explain why.
- Never stage, commit, push, open PRs, create tags or releases, or send or publish anything, even if asked: it is up to the user.
  Never bring changes, as with `git fetch` or `pull`. The only Git-related change is the ignore rules, with confirmation.
- Do not query a PR with `gh`, also to review it, except where `references/reviews.md` says so.
- Never change the skills or the data of another tool, or folders that existed before Dossier.
- Never store credentials. If existing material has some, warn without repeating them. In material you are about to
  save, put `[credential removed]` in their place.

## Language

Answer in the user's language. Write the documents, titles included, in Spanish unless the user asks for another
language: chatting in English is not asking for it. A unit goes on in the language it already has. Unit names, fixed
file names, metadata and section names are always in English.

## Units

A unit is a folder with one piece of work: an analysis, the review of a ticket or a release. Its `README.md` says
what state it is in, what comes next and what to read.

Read each reference once per session, before the first time you do what it covers:

| Reference | Before |
|---|---|
| `references/search.md` | Looking for a unit, or listing them |
| `references/structure.md` | Creating a unit or any file in it or in `backlog/`, or changing a README, even to close or reopen a unit. Writing a side finding or an idea |
| `references/analysis.md` | Working on an analysis, or saving one. Recording that a document was sent, or replacing or correcting one that was |
| `references/reviews.md` | Reviewing code to save it, even **before looking for its unit**. Saving a review, deciding about its findings, or writing its comment or its report. Listing what is waiting, or closing a review or several units |
| `references/outputs.md` | Writing a handoff or a request to another project. Saving a delivery text or a changelog, or offering to. Working on a release, reviewing its integration or recording its publication |

**Finding units.** Look in the category folders of `data.path`, by folder name and in each README: `ticket`, `branch`,
the title, `Summary` and any PR it mentions. Search as `references/search.md` says: any other way can skip units
without warning, and lead to a duplicate.

- A unit is always inside `data.path` or, when the request names another project, inside the data folder of that one. If a
  folder is from before Dossier, even if it deals with the same ticket, do not read, import or change it, and do not
  present it as saved work.
- If the unit folder the request leads to has no README, another session was cut or is creating it. Show what it has and
  ask before going on, also to continue it or close it. Another folder in that state does not stop the request.

## Write without losing the work of others

Another session may be working on the same unit, and nothing locks the files.

1. Make small edits with your file editing tool, which can notice that a file changed. Do not edit saved files with
   shell commands, and never rewrite a whole README. Creating a file is not editing it: create every new one only as
   *New documents* in `references/structure.md` says.
2. Read the file again right before the first edit of each save, even if you read it or edited it earlier in the
   session. If the tool rejects an edit, or applies it but says that the file had changed, read it again before going on.
3. If your change is still clear and keeps everything the others wrote, retry **once**. If it is already there, do
   not repeat it.
4. In any doubt, do not write. This includes a change by others to the state or the next step that yours would
   contradict. Show what changed, what you wanted to save and what has to be decided.
5. In a README, edit `status` and `Next step` first, and check the answer before the rest: that is where a conflict
   shows. If it appears when some edits were already applied, stop, say which ones and propose how to leave the README
   consistent.
6. Do not use an edit to correct content nobody asked to change.

## Content

- The code rules. If a document contradicts it, check the version it talks about and say so if it matters. Do not
  correct the document without authorization.
- Link logs and other heavy material where they are, instead of copying them. If they are outside the data folder, give
  the name and say in words where it is, such as "`safari-log.txt`, in the root of the clone `shop-web`".
- Keep the original results of other skills as they came, in their language and format.
- Your own memory does not duplicate the state of a unit: at most, one line that points to its README.

## Open a unit

When the user asks to save some work:

1. Look for a unit with the same objective. If there is one, continue it. If there is a similar one, show it and ask
   whether to go on with it or to open a related one.
2. If there is none, choose the category and the name, create the unit and say its path. Do not ask for
   confirmation. If the work is still to be done, its README starts with the objective and the next step, so that
   nothing is lost if the session is cut.
3. If you cannot choose with what you know, ask one question, with a proposal.

Create the category folder if it is missing, and then the unit folder with `mkdir` without `-p`, in a command of its own. If the
unit folder already exists, go back to step 1. Always write `README.md`, as *New documents* in `references/structure.md`
says. Add `context.md` only if the user gave material worth keeping, such as the text of the ticket. Apart from
credentials, do not edit that text. Other files appear when they are needed.

## Save

- Compare the conversation with what is saved: decisions, findings, what was discarded and what is pending. Write
  only what is missing. If nothing is, say so and change nothing.
- What is doubtful is saved as pending, not as a decision.
- Once the unit exists, keep it up to date while you work on it, without waiting for another request to save. Reading
  it, resuming it or answering a question about it changes no file.

## Side findings and ideas

- **Side finding.** What comes out of the work on a unit and is outside its scope, a problem or an idea, goes in the
  `side-findings.md` of that unit, with its origin and evidence. Mention it, do not work on it, and go on.
  If the user asks to move it to another destination, it stays here as `promoted`.
- **Independent idea.** One that does not come out of a unit goes to `backlog/`, if the user asks to note it. If they name
  another destination, such as task-ledger, it is recorded there and not here.
- If one of them is already noted, do not repeat it: say so, and add to that entry only what is new.

## Other tools

None of them is required. If one is missing or cannot be read, go on without it, and do not mention it unless the user
asked for it.

- **`doc-writer`.** When it writes a document of a unit, give it as already decided the full path of the file, the
  language of the unit and, if the user approved them, the sections, so that it does not ask again. The path is the one of
  a new document, unless the user asks to rewrite one that exists. Never give it the path of a delivered document: that
  one is replaced as `references/analysis.md` says. It writes that document. The README is yours.
- **sdd-lite.** Right after opening a unit, before reading the code, and before working on one that exists, list the names
  of its changes and read the one about the same ticket or objective. Mention it in the README by its name and clone,
  without copying what it says or its state.
  - They are in `sdd-lite/openspec/changes/<name>/` of the clone. From a worktree, look there and also in the main
    checkout, which is `checkout.main` in the answer of `status.mjs`.
  - `integrations`, in `workspace.yaml` of the data folder, can change that. With `disabled`, do not look. With
    `by-clone`, list also `sdd-lite/by-clone/*/changes/`, beside the data folder, for the other clones. List that exact
    path: each clone there is a link, and a recursive listing or search from above does not enter it. This clone can be
    there too: paths that lead to the same folder are one change.
  - Never write there or offer to: if the change needs something, say so, and the user takes it to sdd-lite.

## Continue a unit

**1. Find it** by ticket, name, branch, PR or path. A unit is open if it is `active` or `waiting`.

| Found | What to do |
|---|---|
| One | Go on with it |
| Several, and the request says which: "the review of APP-120" | Go on with that one |
| Several, only one open | Go on with the open one and mention the others in the summary |
| Several open, or all closed | Show them, with what each one is missing, and ask |
| None | Say so. Create nothing |

**2. Read the minimum:** its README, and the one of the subunit if the next step is there.

**3. Answer what was asked.**

| Request | What to do |
|---|---|
| Only to continue: "let's continue with APP-120" | Show the summary with options and **wait for the choice** |
| To continue with an instruction: "…and compare the two options" | Do that |
| "Go on with the next step" | Do it, unless it is ambiguous or depends on the user or on someone else |
| "Go ahead", after the summary | Do the recommended option, without repeating the summary |

The summary, in the user's language. The turn does not end without it:

> **APP-120 · Slow catalog load** · `active` · updated on 22 Dec
>
> **TL;DR.** The delay comes from requesting the images only when the list ends. There are two possible solutions
> and they have not been compared.
> **Not verified.** How it behaves in Safari.
>
> **How to go on**
> 1. Compare the two solutions **(recommended)**: it is what is missing to decide.
> 2. Check Safari first: it makes sense if it can rule one of them out.

- Give one to three options, the recommended one first and with its reason. If only one makes sense, show only that.
- Take the options from what is documented. If you add one of your own, say so.
- In `waiting`, say who is awaited. In `done`, offer to reopen it.

**4. Read more only after the choice**, in the order of `To resume` or, without it, the current documents that the
step needs. Do it before only if the README is not enough to propose options with a basis. Leave out raw material,
annexes, archived documents and closed rounds, unless the step needs them.

If the next step contradicts another document, ask.

## Close a unit

**The user decides when a unit is closed.** You inform and recommend.

- Find it as in step 1 of [Continue a unit](#continue-a-unit), but if several open units match and the request does not
  say which, ask. If it is already `done`, say so and change nothing.
- "Close APP-131" closes it. Do not check the PR and do not ask to go over what is pending first.
- Seeing what is waiting, and closing several at once, is in `references/reviews.md`, for every category.
- Do not invent a decision for each pending item: they are recorded as unresolved. In a unit with `Rounds`, they are its *Open findings*,
  as `references/reviews.md` says, and not only what the README tells.
- Closing a unit also closes its open round and subunits: name them in the answer. Closing a subunit does not
  close the main unit.
- If its objective is taken up again later, reopen it instead of creating another unit.

## Leave it ready for another session

Only on an explicit request, such as "save it" or "leave it ready to resume". Saying that the session ends or that
the conversation will be compacted is not one.

1. [Save](#save) what is missing in every unit you worked on. Work without a unit gets [one](#open-a-unit).
2. Check that each README is enough to give the summary of [Continue a unit](#continue-a-unit).
3. Answer with the path, the next step and how to resume it, for each unit.

Do not create a prompt or a separate file for this, and do not check Git or PRs.

## Maintenance

Read `references/setup.md` before any of these, except `status`.

| Operation | What it does | Writes |
|---|---|---|
| `init` | Connects this clone to its data, or creates the workspace | With confirmation |
| `status` | Shows project, location, mode and problems | Never |
| `doctor` | Explains the problems and proposes repairs | With confirmation |
| `configure` | Changes a preference or the destination, showing first what will change | With confirmation |

They are operations of this skill, not commands. Repeating one keeps the data, the decisions and the dates.
