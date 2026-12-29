# Outputs

Documents of a unit that someone else receives to act on. Create them only on request.

| File | What it is for | Content, as it applies |
|---|---|---|
| `handoff.md` | Another person or another tool continues the work | Objective, scope, requirements, decisions, constraints, acceptance criteria and open questions |
| `REQ-<repo>-<slug>.md` | Ask another project for a change. One per request. `<repo>` is the repository of that project | Context, current and expected behavior, constraints, interfaces and acceptance criteria |

They go in the root of the unit, or of the stage they are about. If the work has no unit, open one first.

- **If there is already a handoff,** look at who it is for before writing:
  - **Another recipient:** the new one is another document, with a number: `handoff-2.md`. The previous one does not
    change and is still current, whether it was delivered or not. Nothing is recorded as replaced.
  - **The same recipient:** correct the draft in place. If it was delivered, replace it as `analysis.md` says.
  - **It is not clear who one of them is for:** ask once, before writing.
- **If the user asks for the handoff as a package, or to keep it in numbered versions,** it goes in `handoff/vN/`, with its
  README. Once delivered it is not modified, archived or replaced: a change is another version. Duplicate in it only what it
  needs to be understood by itself. "A new version" of a `handoff.md` that exists is not this: it follows the rule above.
- **If the user names a team or a product and not a repository,** ask once which one it is, with a proposal.
- **A `REQ` stays in the unit that originates it.** Opening a unit in the other project takes an explicit request.

## It has to be understood by itself

Whoever receives it does not have this conversation. They do not have the workspace either, unless the user says that they
work in it.

- Start with what it is about and what the recipient has to do.
- What is needed to act is always in the text.
- For someone without the workspace, do not mention units, rounds, stages, finding identifiers or files of it. Say what
  they contain: the fact, the measurement, the reason of the decision.
- For someone who works in it, link the current documents instead of duplicating their detail.
- Name the repository, and the branch or commit the code citations belong to. Do not use absolute paths of a computer.
- Keep apart what is verified, what is inferred and what is still open, and say who decides it.
- Mark as proposed what you add and nobody agreed, such as an acceptance criterion.

Before giving it, read it again as the recipient would: the objective, the result and what to do have to be clear with
nothing else.

## Record it

Add it to `Files`, as a draft and with its recipient, and to `Log`. The state and `Next step` change only if this document
was what was missing. How to record that it was delivered, and how to replace it afterwards, is in `analysis.md`,
*Replace a document*.
