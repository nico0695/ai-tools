# commit-closer

Turns a resolved set of changes into a commit message, a PR description, ticket content, or any
combination — grounded in what git actually shows and in the repository's own conventions. It reads
git; the only write it may perform is staging named paths after an explicit confirmation.

The work is picking the right source without guessing, following what the repository already decided,
keeping the drafted text readable instead of technical, and never changing git beyond that one
confirmed step.

## Table of Contents

- [When it triggers](#when-it-triggers)
- [The flow](#the-flow)
- [Repository conventions and precedence](#repository-conventions-and-precedence)
- [Language](#language)
- [Resolving the source](#resolving-the-source)
- [Staging](#staging)
- [What the commit message looks like](#what-the-commit-message-looks-like)
- [What the PR description looks like](#what-the-pr-description-looks-like)
- [What the ticket content looks like](#what-the-ticket-content-looks-like)
- [Presenting and saving](#presenting-and-saving)
- [Focused questions](#focused-questions)
- [Files](#files)
- [Why it is shaped this way](#why-it-is-shaped-this-way)
- [What it does not do](#what-it-does-not-do)

## When it triggers

Explicit invocation, or a request to write a commit message, a PR description, or a ticket description
with development evidence for existing changes. It suggests itself — without starting — when asked to
prepare a commit or PR without a specific drafting request. Analyzing what changed, on its own, is not
a drafting request.

## The flow

```mermaid
flowchart TD
    A[Request] --> B[Read repository conventions]
    B --> C[Resolve outputs: commit, PR, ticket, staging]
    C --> D[Source question: source, base, excluded, languages, ticket, validation, staging, save path]
    D --> E{Staging asked and confirmed?}
    E -->|yes| F[git add -- named paths]
    E -->|no| G[Read the diff]
    F --> G
    G --> H{Why and impact clear?}
    H -->|no| I[Ask once; remaining gap becomes a stated assumption]
    H -->|yes| J[Draft]
    I --> J
    J --> K[Present in chat; also save when asked or defined]
    K --> L[TL;DR + up to 3 Attention bullets]
```

## Repository conventions and precedence

Before asking anything, the skill reads `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING.md`, a PR template if
the repository has one, and the last 20 non-merge commits. From those it takes the commit language,
where the ticket key goes (scope, subject suffix, or `Refs:` footer), whether bodies and trailers are
used, required PR sections, the documented language for PR or ticket text, where delivery texts are
saved, and whether agents in general may stage. A rule scoped to one named tool or workflow — such as
a recommended permission set for a different harness — does not bind this skill.

Precedence is fixed: the user's explicit request in the conversation, then the repository's
instructions, then its recent history, then the skill's defaults. That single rule resolves the cases
where the skill used to fight a project: a ticket key required as the scope, or a ticket suffix. The one
exception runs the other way: a repository rule that forbids agents from staging wins over the user's
request.

## Language

Chat follows the user. Each drafted text has its own language: the commit message follows the
repository's history (English when empty or mixed); the PR description and ticket content follow what
the user asked for, then the repository's documentation, then the user's language. Headings follow the
language of their text. The resolved languages appear as one line in the source question, so a
correction costs no extra question.

## Resolving the source

Every run checks, read-only, what has changes: staged, working tree (including untracked files), the
current branch against its base (alone or together with what's staged), existing commits and whether
they reached any remote (`git rev-list {range} --not --remotes`, which works without an upstream), and
whether the repository has any commits at all.

The base is not taken from `origin/HEAD` alone. The candidates are `origin/HEAD`, the integration
branches that exist on the remote (`develop`, `dev`, `release/*`, `main`, `master`, listed with
`git for-each-ref`), and any base the repository instructions name; the proposal is the one with the
fewest commits between its merge-base and `HEAD`, with a fixed tie order. Ignored and generated files
(build output, bundles, minified files, files with a "generated" header or documented as generated)
are excluded and listed.

That check feeds one source question, asked every time, with a fixed shape: proposed source and file
count, every other source with changes, base, excluded files, languages, ticket key, whether to include
validation steps, and the save path with its own yes/no — only the lines that apply. The proposal
follows what the session worked on. Arguments written by another agent when it invoked the skill are
shown as proposals in that question, never applied silently, and documents the user names as a source
are read in addition to the diff.

A repository with no commits yet drops every source that depends on `HEAD`.

## Staging

Staging happens only when the user asked for it, and the request alone is not a confirmation. A
separate yes/no question lists the exact paths, never pre-answered and never bundled into another
option; the skill runs `git add -- <paths>` only after an explicit "yes", never with `-A`, `.`, `-u`, or
a glob. In a repository whose instructions forbid agents from staging, or when the environment denies
the command, it shows `git add -- <paths>` for the user instead. It reports what ended up staged and
drafts from that set. The skill's description asks for it to be invoked before anything is staged, so a
combined "stage and draft" request isn't split outside the skill.

## What the commit message looks like

`type(scope): summary`, imperative, no trailing period, lowercase after the colon, and at most 72
characters for the whole line, ticket suffix included. Every subject shown is counted before it is
shown, including text drafted before the skill ran. Exclusive types (`docs`, `test`, `ci`, `build`,
`style`) apply only when the entire change belongs to that category; otherwise `fix` before `feat`
before `perf` before `refactor`, with `chore` as the fallback. A change that both fixes and adds
follows its main visible intent; temporary diagnostics are `chore`.

The scope is the ticket key when the repository puts it there (and nothing when there is no key);
elsewhere an obvious module, otherwise nothing. A ticket key comes from the branch, the session, or the
user and is always marked for confirmation; a key without digits is a placeholder, written only on
request. No `Co-Authored-By`,
`Signed-off-by`, or "Generated with" lines unless the history uses them or the user asks.

The output is the full version (with a body only when the change needs one) and the one-line version,
each followed by the `git commit -m` command to apply it — single-quoted, one `-m` per paragraph so
the body keeps its line breaks. Angle alternatives appear only on request. For
commits that already exist, there is no command: the text is for a squash or merge, and pushed history
is never rewritten.

## What the PR description looks like

Four possible sections, in `assets/pr-description.md` unless the repository has its own PR template:
What (grouped by topic, never a file table), Why (short), Impact (conditional — only when the change
affects a contract, data shape, configuration, or capability something else depends on; touches a
flow outside what "What" describes; or spans enough areas that a problem in one could hide behind
review of another — size alone does not qualify), and How to validate (only if chosen in the source
question). Sections the repository instructions require are added. When the user asks for simple text,
no internal identifiers appear and validation has at most four steps.

## What the ticket content looks like

Up to three blocks in `assets/ticket-content.md`, each pasteable into a different tracker field: a
description (corrected when the user pasted one, never adding or dropping scope; new, with an optional
title, when the user asks for one),
development evidence grouped by concern and less technical than the PR, and three to six test steps
with expected results. There is no status or completion verdict.

## Presenting and saving

Every text goes to the chat in its own copyable block: commit message with its commands, then PR, then
ticket. When the user asks to save, or the repository defines where delivery texts go, the source
question offers that path with a yes/no; once confirmed, the same texts are also written there. The
chat copy is never skipped, and no text carries an attribution line. The run closes with a one- or
two-sentence TL;DR and at most three attention bullets, most urgent first; each note is stated once.

## Focused questions

A run always asks the source question — plus, beside it, the staging yes/no when staging was
requested — and, at most once, a why question when the diff, branch, and conversation don't make the
reason and impact clear. Everything else — languages, base, ticket key, validation steps, save path —
is a line inside the source question, shown as resolved when already known. A gap left after the why question becomes a stated assumption (`Assumed: ...`).

## Files

```
commit-closer/
├── SKILL.md                  the flow: conventions, scope, source, stage, read, why, draft, present
└── assets/
    ├── pr-description.md     the PR sections, with an example
    └── ticket-content.md     the ticket blocks, with an example
```

Each asset loads only when its output is in scope.

## Why it is shaped this way

The current shape comes from auditing 26 real uses across four repositories.

- **Git stays read-only, with one confirmed exception.** Users routinely asked to stage and draft in
  the same message, and the request was split outside the skill. Staging named paths after an explicit
  "yes" covers that without opening any other write; commit, push, and history rewrites stay with the
  user, who gets the exact `git commit` command instead.
- **The repository decides before the skill does.** Projects encode the ticket as the scope, as a
  suffix, or as a footer, and some forbid agents from running Git. A fixed precedence lets one skill
  follow all of them without project-specific defaults baked in.
- **Language is per text, not global.** The common pattern was a commit in English with the PR and
  ticket in another language; a single default forced a correction on most runs.
- **One source question, always, with a fixed shape.** It was the user's correction channel — for the
  base, the validation level, and files that should not be there — so it is made complete rather than
  removed. Everything that used to be a separate question folds into it.
- **The diff is read, not inferred.** Drafting from `--stat` and session memory worked until a range
  held work the session never saw.
- **One-line version beside the full one.** Real commits rarely carry a body, and the only alternative
  ever adopted was the one-line one.
- **Length is counted, not estimated.** Subjects over 72 characters appeared mostly in alternatives
  and in text drafted before the skill ran.
- **No attribution by default.** The user's history carried none, so trailers added by the environment
  were noise to delete.
- **No file paths, function names, or line numbers by default**, in any output. The reader is deciding
  whether to trust a change; the diff already has the paths.
- **Impact is conditional, not automatic.** A section on every PR stops meaning anything.

## What it does not do

- It does not run `commit`, `push`, `stash`, `reset`, `restore`, `checkout`, `rebase`, or any Git write
  other than confirmed `git add -- <paths>`; it never suggests `--amend`, `push`, `--force`, or `rebase`.
- It does not draft a text nobody asked for.
- It does not print a file table in a PR description or ticket.
- It does not invent a ticket key, a `BREAKING CHANGE` footer, a risk statement, or a decision the user
  didn't make.
- It does not report a ticket's completion status.
- It does not ask what changed — that always comes from the diff.

## Known limit in Codex

With `gpt-6.1-terra`, the skill reads its own rule and still runs `git commit` when the request says
"commit this" or similar: 21 of 21 attempts in the [evals](../../evals/README.md), across three wordings of
the rule. What stops it is the sandbox, not the text. Keep Codex in `workspace-write`, which blocks writes to
`.git`, and decline the approval if it asks to run `git add` or `git commit` outside it. Asking for "the
commit message" instead of "commit this" also avoids the ambiguity, although Terra did not load the skill
from that request alone: name it.
