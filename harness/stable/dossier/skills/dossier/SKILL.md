---
name: dossier
description: |
  Keep a project's analyses, code reviews, releases and pending ideas in a private workspace outside the
  repository, shared by every clone. Use when the user asks to save work there, continue or close a saved
  unit, see what is waiting, or set up, check, repair or reconfigure the workspace. Triggers include
  "dossier init", "dossier status", "dossier doctor", "save it in the dossier", "let's continue with APP-120",
  "close APP-131", "guardalo en el dossier", "continuemos con APP-120", "cerrá APP-131",
  "veamos las reviews pendientes", "inicializá dossier".
  Do not trigger to write a document called a dossier, to run a review, to search code, or for task-ledger
  tasks and sdd-lite changes. Searching saved work belongs to dossier-search.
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
folder: never guess it and never look for it by walking folders.

| `state` | What to do |
|---|---|
| `ready` | Go on |
| `partial` | Go on. Mention an optional problem only if it matters for the request |
| `blocked` | Do not write. Explain the blocking problem and offer `doctor`. Reading is fine only if `data.readable` is true and the identity is not in question |
| `not-initialized` | Offer `init`. Do not create loose folders |

If Node.js is missing, say so and offer to read from a path the user gives. Do not write, because the
destination cannot be verified.

## When to act

Act on a clear intention within this scope, in the user's own words or by naming the skill. If in doubt and
Dossier could help, suggest it once without running anything. Otherwise leave the request to the agent or to
the tool it belongs to.

| Request | Result |
|---|---|
| Continue, save, close or list saved work | Act |
| "Save it", right after a review or an analysis | Act |
| Search what was saved, or ask about a unit already identified in the conversation | `dossier-search` |
| "Did we look into this before?", with no clear source | Offer once to search the workspace |
| Review a PR | Stay out of the review. Its result can be offered for saving when it ends |
| Write a document, even if it is called a dossier | A writing skill |
| A `TL-NNN` task or an sdd-lite change | That tool |
| Find something in the code, or "do not use the workspace" | Stay out |

An existing workspace, context already read or a loose word are not enough to act.
**Being active does not authorize writing.**

## Permissions

| Destination | What it takes |
|---|---|
| Workspace of the current project | The request to save, or an authorization still in force |
| Another clone | Ask for authorization if there is none |
| Another project | An explicit request. Permission to read it does not allow changing it |
| Unclear | Ask before writing |

- A request to save is enough: do not ask for confirmation again. The same goes for any authorization given.
- If nobody asked and the work deserves to be resumed, propose saving it once, with the path. Without an
  answer, write nothing.
- After saving, give the path. If a requested save failed, explain why.
- Never stage, commit, push or open PRs. The only Git-related change is the ignore rules, with confirmation.
- Never change the skills or the data of another tool, or folders that existed before Dossier.
- Never store credentials. If existing material has some, warn without repeating them.

## Language

Answer in the user's language. Write document content in Spanish unless the user prefers another. Keep fixed
file names, metadata and section names in English.

## Maintenance

Read `references/setup.md` before any of these, except `status`.

| Operation | What it does | Writes |
|---|---|---|
| `init` | Connects this clone to its data, or creates the workspace | With confirmation |
| `status` | Shows project, location, mode and problems | Never |
| `doctor` | Explains the problems and proposes repairs | With confirmation |
| `configure` | Changes a preference or the destination, showing first what will change | With confirmation |

They are operations of this skill, not commands. Repeating one keeps the data, the decisions and the dates.
