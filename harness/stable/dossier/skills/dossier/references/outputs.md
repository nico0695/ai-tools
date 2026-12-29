# Outputs

What a unit gives to other people: the texts of a delivery, handoffs, requests to other projects, and releases with their
changelog.

- [Save, publish and record](#save-publish-and-record)
- [Which document](#which-document)
- [Deliveries](#deliveries)
- [Releases](#releases)
- [It has to be understood by itself](#it-has-to-be-understood-by-itself)
- [Record it](#record-it)

## Save, publish and record

They are three different things, and one never implies the next:

| What | Who does it | What changes in the unit |
|---|---|---|
| Save a text | You, on request | The document, which is a draft |
| Send it, open the PR, create the tag or publish the version | The user, or another tool. Never you: see *Permissions* in `SKILL.md` | Nothing |
| Record that it was sent, or that the version was published | You, when the user says that it happened | The README |

If the user asks you to publish, say that it is up to them, give the path of the text and leave the unit as it is. Do not
write that something was sent or published because its text is ready.

## Which document

Create them only on request.

| File | What it is for | Content, as it applies |
|---|---|---|
| `delivery.md` | The texts of an own delivery: a PR, a ticket or a message for the team. See [Deliveries](#deliveries) | The text that was written |
| `handoff.md` | Another person or another tool continues the work | Objective, scope, requirements, decisions, constraints, acceptance criteria and open questions |
| `REQ-<repo>-<slug>.md` | Ask another project for a change. One per request. `<repo>` is the repository of that project | Context, current and expected behavior, constraints, interfaces and acceptance criteria |
| `changelog.md` | Tell who uses the product what a version brings. See [Releases](#releases) | What changes for them |

They go in the root of the unit, or of the stage they are about. If the work has no unit, open one first. If the
work of a delivery fits in no category, propose one and ask.

- **If there is already a handoff or a delivery,** look at who it is for before writing. In a delivery, look also at which
  change it is about:
  - **Another recipient, or another change:** the new one is another document, with a number: `handoff-2.md`, or
    `deliveries/NN-<slug>.md`, from `02-`, because the first delivery is always `delivery.md`. The previous one does not change
    or move and is still current, whether it was delivered or not. Nothing is recorded as replaced.
  - **The same:** correct the draft in place, [without redoing it from scratch](#correct-a-draft). If it was delivered, replace it
    as `analysis.md` says.
  - **It is not clear who or what one of them is for:** ask once, before writing.
- **If the user asks for the handoff as a package, or to keep it in numbered versions,** it goes in `handoff/vN/`, with its
  README. Once delivered it is not modified, archived or replaced: a change is another version. Duplicate in it only what it
  needs to be understood by itself. "A new version" of a `handoff.md` that exists is not this: it follows the rule above.
- **If the user names a team or a product and not a repository,** ask once which one it is, with a proposal.
- **A `REQ` stays in the unit that originates it.** Opening a unit in the other project takes an explicit request.
- A comment on someone else's PR is not a delivery: it goes in `pr-comments.md`, as `reviews.md` says.

### Correct a draft

This is also for a changelog. The user may have edited the file by hand, and it may have more than what is being redone:

- Read it, start from it and change only what is new or what was asked for. The rest stays as it is, word for word.
- If another tool wrote a new version of one text, replace only that text. If the saved one has something that the new one would
  lose, such as a correction of the user, keep it and say so.

## Deliveries

Another skill, such as `commit-closer`, writes the text with its own method. You only keep it, **exactly as it was
written**. The only differences allowed are a credential, as *Permissions* in `SKILL.md` says, and what
[Correct a draft](#correct-a-draft) keeps. If something in it is not understood outside the workspace, say so and do not correct
it. If the user asks you for the text and no skill writes it, write it as [below](#it-has-to-be-understood-by-itself).

**When to offer it.** If the user asked to save it, save it without asking. If not, offer it once, with the path, when there is a
unit about that work and the project has the instruction block or Dossier was already used in the conversation. **Offer it after
the text,** and not in a question of the tool that writes it. Do not offer it, or mention saving, in any of these cases:

- **It was already saved, or its place was already discussed,** also if it is a file outside the dossier: the tool that wrote it
  saved it, with or without asking (a temporary file does not count), or asked about it, whatever the answer was, or the user said where. A second copy is only
  made if the user asks for it. This is also for a changelog.
- It belongs to an sdd-lite change, or it is only a commit message.
- No unit is about that work.

**Where it goes.** In the unit the change comes from: with an analysis and its review, the analysis. The PR and the ticket of the
same change are one delivery and share `delivery.md`, also if one is written later and the file is still a draft. When there is
more than one text, each goes under a `#` heading of its own, above the ones of the text. Leave out the commit message, unless
the user asks for it, and say so.

**Each file has only one writer.**

- **In the unit, it is you.** Never give the tool a path there. It leaves the text in the chat, and you save it from there without
  asking again.
- If the text was saved outside the unit, it is already saved: do not copy, move or edit that file. Only if the user then asks for
  it in Dossier too, save a copy in the unit.

## Releases

```text
releases/<unit>/
├── README.md              state, what goes in, and related reviews
├── changelog.md           one per version, for who uses the product
├── side-findings.md       optional
└── review/rN-<commit>/    optional: reviews of the integration
```

There is no process of its own: the unit is opened, continued and closed like any other. `Summary` says what goes in, and
`related` links the reviews and the analyses of what goes in. If its title says that the folder is of another version, ask before
using it.

| Request | What to do |
|---|---|
| "Let's prepare 7.2 in the dossier" | Open the unit, or continue it, with what goes in. Without a changelog yet, it is `active`, and `Next step` is the changelog (agent): propose it, without writing it or reviewing anything yet |
| "Write the changelog of 7.0" | Write it in the chat and offer once to save it, with the path, if the project has the instruction block or Dossier was already used, unless it was already saved or its place was discussed, as in [Deliveries](#deliveries). It does not need a unit yet: accepting opens it |
| "…and save it" | Save it in the unit of the version, as [below](#the-changelog). Open the unit if there is none |
| "Review the integration of 7.0 and save it" | A round of review, [inside the release](#review-the-integration) |
| "7.0 was published" | Record it, and close the unit if it is open: see [The publication](#the-publication) |

What goes in comes from the user, from the commits that the clone has and from the saved units. If it is not clear, ask. Do
not look up tickets, PRs or the publication, and do not offer to follow them.

The state is the one of *States* in `structure.md`. A review of the integration that nobody asked for is not missing: with the
changelog ready and nothing to correct, the release is `waiting`, and `Next step` is to publish it (user).

### The changelog

- **One per version,** `changelog.md`, in the root of the unit and never inside a round. All the reviews of the version share it.
- For who uses the product: what they can do now, what works differently and what was fixed. Without tickets, commits, rounds
  or names of the code.
- **If there is one, it is never written again from scratch,** also if the user asks to write the changelog of that version: it is
  [a draft to correct](#correct-a-draft) or, if it was delivered, a document to replace.
- It changes only if what goes in changes. A review does not change it by itself, and neither does correcting an error that was
  never published.
- When the user says that the version was published, it is a delivered document. If it has to be corrected, replace it as
  `analysis.md` says, and recommend archiving the original, so that there is still only one.
- The changelog of the repository, if it has one, belongs to the project: do not change it.

### Review the integration

It follows `reviews.md`, with these differences:

- Look for the unit with the same command, on `<data>/releases`. In that file, the root of the unit is here its `review/`
  folder: create it first, and then the round, `review/r1-<commit>/`. The numbering, the type and the last round are the ones
  of that folder.
- `Rounds` goes in the README of the release, with links such as `review/r1-511c80f/ledger.md`.
- After the verdict the release is `waiting`, for the user, only if there is nothing left for you to prepare.
- The review of one ticket or PR that goes in the version is not a round of the release: it goes in `reviews/`, linked both
  ways.

### The publication

**A release is closed when the user says that it was published, cancels it or closes it,** and never because of what you see in the
clone. Do not check anything or ask for confirmation.

| The user says | What to record |
|---|---|
| "7.0 was published" | `done`. In the `Log`, the date of the publication and what was left unresolved, open findings included. In `Files`, `changelog.md` as delivered |
| The same, and the unit is already `done` | The date in the `Log` and `changelog.md` as delivered. Do not reopen it |
| "Close 7.0", without having said that | `done`. The `Log` says that it was closed by their decision and that the publication was not confirmed. `changelog.md` is still a draft |
| "7.0 is cancelled" | `done`. The `Log` says that it was cancelled. `changelog.md` is still a draft |

**The proof of the project.** `PROJECT.md` or the documentation of the repository can say that a tag, a merge or a branch proves
the publication. Look at it only for the list of `reviews.md`, in what the clone already has, such as `git tag --list`, and never
on the network. It lets you recommend closing the release. If the user accepts, that counts as saying that it was published.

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
nothing else. In a changelog, what applies is that it is understood without the workspace.

## Record it

Add it to `Files`, as a draft and with its recipient, and to `Log`. The state and `Next step` change only if this document
was what was missing: a unit that is `done` stays `done`. How to record that it was delivered, and how to replace it afterwards,
is in `analysis.md`, *Replace a document*. If only some texts of a `delivery.md` were sent, say which: the document is already
delivered. If it is replaced, the line of the new one also says which of its texts had already been sent.
