# Analysis

How to work on an analysis, from a concrete question to one with several rounds and stages. Names, states and links are
in `structure.md`.

- [Start](#start)
- [Work](#work)
- [Where each document goes](#where-each-document-goes)
- [Correction, round, stage or new unit](#correction-round-stage-or-new-unit)
- [Replace a document](#replace-a-document)
- [End](#end)

## Start

If it is going to be saved, open the unit first and then do the check of sdd-lite, both as `SKILL.md` says.

| Type | Signs | What to do |
|---|---|---|
| Formal | Compare alternatives, review several components or repositories, use subagents or make a decision | Present a brief plan and wait |
| Bounded | A concrete question, with few sources and a direct result | Say in one line what you are going to check, and go on |

What the user says comes first, such as "without a plan". If in doubt, present the plan. If a bounded analysis grows,
stop and propose one.

The plan goes in the chat: objective and exclusions, what is reviewed and in which order, expected result, and only the
questions that change the analysis, each with a recommendation. Once confirmed, save it as `plan.md` only if it helps to
go on with the work.

The pauses of an analysis validate its content, not the saving. A request to save does not skip them, and while you wait
the README still says where the work is and what is awaited.

## Work

1. Go on by yourself. Stop if a finding contradicts the objective or invalidates part of the plan, if the scope has to
   grow, if the user has to choose between paths, or if an access, a fact or a test only the user can provide is missing.
   Present one decision at a time, with alternatives and a recommendation. Meanwhile, go on with what does not depend on
   the answer.
2. Go step by step only if the user asked for it in the first message. Otherwise do not ask about it or offer it.
3. Contrast the conclusions with the code or the logs and cite the source, such as `src/catalog.js:42`. Keep apart
   what is verified, what is inferred and what is pending.
4. Use subagents only if the volume justifies it and they are authorized. You coordinate and verify what matters. The
   work is the same without them.

## Where each document goes

It depends on what it is for, not on who wrote it. Create each one only when it adds something.

| Path | What goes there |
|---|---|
| Root of the unit | What is needed to understand the work and go on |
| `context.md` | The original material the user gave |
| `plan.md` | The plan **of the analysis** |
| `NN-<slug>.md` | Working documents and results |
| `decision.md` | Decisions made, open and replaced, if the README is not enough for them |
| `side-findings.md` | What was found out of scope. See `structure.md` |
| `annex/` | What the README recommends to go deeper: detail, inventories, documents of third parties |
| `work/` | Intermediate and raw material: answers of subagents, scripts, short logs. What the user calls "temp" goes here |
| `old/` | Archived documents. See [Replace a document](#replace-a-document) |
| `rN-<slug>/` | Another round: `result.md`, what it gave and the first thing to read. Optional: `NN-<slug>.md` and `work/` |
| `stages/<id>-<slug>/` | A stage, with its own README |

- The plan to **implement** goes in the sdd-lite change, written by that tool. If the user asks you for it, do not write
  it: leave the decision and the constraints in `Summary`, say that the plan belongs to sdd-lite, and in which change if
  there is one, and let the user start it there.
- That plan goes in `NN-implementation-plan.md` if the user still wants it in the unit, if the project does not use
  sdd-lite, which includes `disabled`, or if its skills are not available. In this last case say so once, although missing
  tools are not mentioned: the plan is not where the project keeps them.
- A redesign that comes out of a code review is an analysis linked to it. A simple correction stays in the review.

## Correction, round, stage or new unit

| What changes | What to create |
|---|---|
| An error or a detail | Nothing: correct it in place, and record it in the README, `updated` and `Log` included, however small it is. If the document was delivered, [replace it](#replace-a-document) |
| New evidence or tests about the same objective | A round, from `r2-<slug>/`. The first one is the root and has no folder |
| A partial objective with a state of its own | A stage. It is a subunit, and it does not contain other stages |
| Another investigation | A new unit, linked both ways |

- A round starts when there is new evidence and the latest round, which can be the root, already has a saved conclusion.
  What arrives before that, also a test you asked for, is part of that round and goes in its documents.
- New evidence goes in its round. Do not rewrite the documents of the earlier ones with it.
- **After a round, a stage or a replacement, the main README says what is current in the whole unit:** `Summary` has the
  conclusion that holds now, `main` points to the documents that hold it, and `Files` marks what stopped being valid,
  all or in part, and what replaces it. It has to be clear without opening anything else.
- In the main README, each stage has one line in `Files`, with its state and a link to its README.

## Replace a document

A document is **delivered** when the user says that it was sent. Then record it in `Files` and `Log`, with the date.
Without that note it is a draft: correct it in place, without asking.

A delivered document never changes. To replace it, ask once where the original stays, with a recommendation, and do not
move it without an answer:

| Option | Recommend it if | Result |
|---|---|---|
| Keep it in place | Others refer to it | The new one has the same name with a number at the end: `02-loading-options-2.md`, and `02-loading-options-3.md` the next time |
| Archive it | It is obsolete | The original goes to `old/`, in the folder where it was, and the new one takes its name |

To archive it, in this order, so that a session that is cut never leaves a draft marked as delivered:

1. Create `old/` if it is missing. **Nothing in it is overwritten:** if the name is taken, the document that enters adds a
   number in the same way, such as `old/02-loading-options-2.md`.
2. Move it with a command that does not overwrite, such as `mv -n`, and check that it is in `old/` and no longer in its
   place.
3. **Update the README before writing the new one:** in `Files`, change its line to the new path, with its delivery date,
   and add the line of the new one as a draft.
4. Only then, write the new one.

Then `main` points only to what is current, and `Files` and `Log` record the replacement. If you archive it, correct the
links of the unit, except inside delivered documents, and warn that external ones may break.

## End

- **Formal.** Show in a single message the TL;DR with the recommendation, what is verified and what is not, the open
  decisions and the sections you propose for the document. **Wait, and then write it.** Accepting the plan is not
  accepting this. Do not wait if the user already gave the structure or asked for the document without validating it first.
  Without a unit, that message also says that it is not saved and proposes saving it, as *Permissions* in `SKILL.md` says:
  the document is written only if the user accepts.
- **Bounded.** Answer in the chat. Write a document only if the user asked for it or if the README is not enough to
  understand the result and go on.

The base structure of a document is TL;DR, problem, how it works today, alternatives and recommendation, and pending
items. Leave out what does not apply.

When your work is finished, the unit is `waiting` if a validation or a decision of the user is missing, and `done` when
the user confirms the result or closes it. Choosing an option does not end it if there is still work for you, such as
defining the details. Not every decision has to be resolved to close it.

If intermediate files are left over, propose which ones to delete and wait. Never one that a document cites as its source.
You may suggest how to go on, without starting it.
