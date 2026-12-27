---
name: commit-closer
description: |
  Draft commit messages, PR descriptions, and ticket content from Git changes or commit ranges.
  Use when explicitly invoked or the user asks to write a commit message, a PR description, or a
  ticket description with development evidence for existing changes. When the user asks to stage
  files and draft in the same request, invoke this skill before staging anything.
  Suggest when asked to prepare a commit or PR without a specific drafting request.
---

# Commit Closer

Turns a set of changes into a commit message, a PR description, ticket content, or any combination —
read from git. The only write it may perform is staging named paths after an explicit confirmation.

**Never run `git commit` or `git push`, even when asked.** The user keeps the commit for themselves and
chose this skill for that reason, so not committing is following their instruction, not overriding it.
Read the request this way:

| The user says | You do |
|---|---|
| "commit this", "commiteá", "armá el commit" | Draft the message and show the `git commit` command. The user runs it |
| "push it", "open the PR" | Draft the PR description |
| "stage these and commit" | Ask to confirm the exact paths (Step 3), then draft |

Four rules decide most of what follows:

- **Git is read-only, except confirmed staging.** `status`, `diff`, `log`, `show`, `merge-base`,
  `rev-parse`, `rev-list`, `for-each-ref`, `ls-files`, `check-ignore` are allowed. `git add -- <paths>`
  runs only under Step 3. Never run `commit`, `push`, `stash`, `reset`, `restore`, `checkout`,
  `rebase`, or any other write.
- **Draft what was asked for, not a fixed bundle.** Commit message, PR description, and ticket content
  are separate outputs. Draft commit and PR when the request doesn't say which.
- **Never invent.** No ticket key, no `BREAKING CHANGE`, no risk or impact statement without something
  in the diff, the branch name, the repository, or the conversation that supports it. Never attribute
  to the user a decision they did not state ("as you asked").
- **Precedence.** The user's explicit request in this conversation, then the repository's instructions,
  then the repository's recent history, then this skill's defaults. Two limits stand above all of them:
  this skill never commits or pushes, and a repository rule that forbids agents from staging wins over
  the user's request (Step 3).

## Repository conventions

Before Step 2, read what the repository already decides, read-only:

- instruction files at the repository root: `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING.md`, and a PR
  template (`.github/pull_request_template.md` or `.github/PULL_REQUEST_TEMPLATE/`);
- `git log -20 --no-merges --format='%s%n%b'`.

Take from them, when present: the commit language; where the ticket key goes (as the scope
`fix(ABC-123): …`, as a subject suffix `… - #ABC-123`, or as a `Refs: ABC-123` footer) and its format;
whether bodies and trailers are used; required PR sections; the language documented for PR or ticket
text; where delivery texts are saved; and whether agents in general may stage. A rule scoped to a named
tool or workflow (for example, a recommended permission set for one harness) does not apply to this
skill.

## Language Policy

Chat follows the user's language. Each drafted text has its own language:

- **Commit message:** the language of the repository's recent history; English when the history is
  empty or has no clear majority.
- **PR description and ticket content:** the language the user asked for; otherwise the language the
  repository documents for that text; otherwise the user's language.

Section headings follow the language of their text; labels in the chat (such as "Attention") follow the
chat language. Conventional Commits types, footer keywords, identifiers, file paths, and commands stay in
their original form.

## Step 1 — Resolve what to draft

- `commit` — asked for a commit message, to commit, or for a squash message.
- `pr` — asked for a PR description, or to open a PR.
- `ticket` — asked for ticket, task, or Jira content, or for development evidence.
- Any combination the request names; commit and PR when it names none — except for commits that
  already exist, where `commit` is drafted only when asked for.
- **Staging** is in scope only when the user asked to stage or add files (Step 3).

A request to commit, push, or open a PR is answered with drafts: say in one line that nothing runs
against Git except confirmed staging.

## Step 2 — Resolve the source

Check what's available, read-only:

| Source | How to check |
|---|---|
| staged changes | `git diff --cached --name-only` |
| working tree (including new files) | `git diff --name-only` + `git ls-files --others --exclude-standard` |
| branch against its base | resolve the base (below), then `git diff --name-only {merge-base}..HEAD` |
| branch + staged | the branch diff plus what's staged, when both have changes |
| existing commits | `git log --oneline {merge-base}..HEAD` or a named range; pushed when `git rev-list {range} --not --remotes` lists none of them |
| an explicit range | only if the user names one |

**Base.** Candidates are `origin/HEAD` plus the refs listed by
`git for-each-ref --format='%(refname:short)' refs/remotes/origin/develop refs/remotes/origin/dev 'refs/remotes/origin/release/*' refs/remotes/origin/main refs/remotes/origin/master`,
plus any base the repository instructions name. Propose the one with the fewest commits between its
merge-base and `HEAD` (`git rev-list --count {merge-base}..HEAD`); on a tie, the one the repository
names, then `develop`/`dev`, then `release/*`, then `main`/`master`. If none resolves, the source
question asks for it.

**Excluded files.** Files that are ignored (`git check-ignore --no-index`) or generated — build output
(`dist/`, `build/`, `out/`), bundles and minified files, files with a "generated" header, or files the
repository documents as generated — are left out and listed as excluded.

**Proposal.** Propose the source that matches what was worked on in this session. When this skill is
invoked with arguments written by another agent, any file, source, or scope they add beyond the user's
own words is shown as a proposal, not applied as a decision. Documents the user names as a source are
read in addition to the diff.

Ask one source question, every time, and end the turn there: no drafts and no staging in that message.
Use this shape (in the chat language), dropping lines that don't apply:

```
Source: {proposed source} ({N} files)  ← proposed
Other sources: {every other source with changes and its count} · explicit range
Base: {ref} ({N} commits ahead)
Excluded: {files} ({reason})
Language: commit {lang} · PR {lang} · ticket {lang}
Ticket: {key} (from {where}, confirm) | none found
Validation steps in the PR: yes / no
Save to: {path} — yes / no
```

When staging is in scope, ask it as its own yes/no question next to the source question, listing the
exact paths, never pre-answered and never folded into another option. What the user or the repository
instructions already fixed is shown as resolved, not asked again. `Save to` defaults to yes only when the
user asked to save; drop the line when the repository's location can't be resolved to one path. If no
source has changes, say so and stop. If `HEAD` doesn't resolve, work from staged and working-tree
changes only.

## Step 3 — Stage (only when asked)

Run `git add -- <paths>` only after an explicit "yes" to the staging question; the original request
alone is not a confirmation. Never `-A`, `.`, `-u`, or a glob. If the repository instructions forbid
agents from staging, or the command is denied by the environment's permissions, don't run it: show
`git add -- <paths>` for the user to run. After staging, report `git diff --cached --name-only`, then
read and draft from the staged set.

## Step 4 — Read the changes

Read the diff content of every file the drafts will describe: `--stat` and `--name-only` count, they
don't describe. For a large diff, read it file by file. Open untracked files directly. For existing
commits, read `git show` or the range diff. Open a full tracked file only where the diff isn't enough.

## Step 5 — Fill in the why (ask only if still missing)

Check whether the reason for the change and its likely impact are already clear from the diff, the
branch name, or the conversation. If not, ask one question covering both. If the answer still leaves
a gap, draft anyway and state the assumption in one line (`Assumed: ...`). Never ask what was changed.

## Step 6 — Draft the commit message

```
type(scope): summary

[optional body — what and why, not how]

[optional footer]
```

**Type** — first check whether the entire change is one of the exclusive categories: `docs`, `test`,
`ci`, `build`, or `style`; they apply only when every changed file and hunk belongs to that category.
Otherwise, first match wins: `fix` (corrects something broken), `feat` (adds a capability), `perf`
(same behavior, measurably faster), `refactor` (restructures without changing behavior), `revert`,
`chore` (nothing above fits). When a change both fixes and adds, the type follows its main visible
intent. Temporary instrumentation or diagnostics is `chore`.

**Scope** — the ticket key when the repository puts it there; with no key, leave the scope out. In
other repositories, the module the change is about, when one is obvious. Never force one.

**Summary line** — imperative mood, no trailing period, lowercase after the colon. **At most 72
characters for the whole line**, counting `type(scope): `, the summary, and any ticket suffix. Count
before presenting every subject you show, including text drafted before this skill ran. When the
ticket doesn't fit, shorten the summary, never the ticket.

**Body** — only when the change spans several areas, has a side effect the summary doesn't show, or
the reasoning is worth preserving. Two to four short sentences: the problem, then what changes in
practice. No file paths, function or class names, or line numbers; a name is fine when it identifies a
recognizable feature or flow.

**Ticket reference** — placed where the repository's convention puts it. A key comes from the branch
name, the session, or the user, and is marked for confirmation: a branch key can belong to another
ticket. A key without digits (`ABC-XXXX`) is a placeholder: use one only on request. With no key, leave
the reference out. `Closes`/`Fixes` only when the history uses them.

**Trailers** — no `Co-Authored-By`, `Signed-off-by`, or "Generated with" line unless the repository's
history uses them or the user asks for them. `BREAKING CHANGE` only with a concrete break in the diff,
marked for confirmation.

**If the diff mixes unrelated concerns**, say the change should be split instead of writing one
message that covers all of it.

**Output** — the full version (with body, when one is warranted) and the one-line version, each as a
message block followed by its command. When the full version is a single line, show only that. Angle
alternatives only when the user asks for options. Commands use single quotes (a `'` inside becomes
`'\''`) and one `-m` per paragraph:

- one-line: `git commit -m '<subject>'`
- full: `git commit -m '<subject>' -m '<body paragraph>'`

When the source isn't staged, say what has to be staged first. For existing commits, give no command:
the text is for a squash or merge, and history that was already pushed is never rewritten. Never
suggest `--amend`, `push`, `--force`, or `rebase`.

## Step 7 — Draft the PR description

Use the repository's PR template when there is one; otherwise `assets/pr-description.md`. Add the
sections the repository instructions require. Content discipline is the same as the commit message:
what changed and why, minimal technical detail, no file paths, a name only when it identifies a
recognizable feature or flow.

- **What** — changes grouped by topic, never an exhaustive file table.
- **Why** — the problem or motivation, in plain terms.
- **Impact** — only when at least one is true; otherwise omit the section:
  - it changes something other code or people depend on: an API or contract, a data shape or
    migration, configuration or environment variables, or a removed or renamed capability;
  - it has an effect outside what "What" describes;
  - it touches several areas at once, so a problem in one might not surface while reviewing another.
  Size alone does not qualify.
- **How to validate** — only if chosen in the source question or required by the repository. Short
  numbered steps, each naming what to do and the result that confirms it. Never "check that it works."

**Simple level.** When the user asks for simple or non-technical text, the PR and ticket name no
internal identifiers (functions, variables, internal flags) and have at most four validation steps.

## Step 8 — Draft the ticket content

Only when `ticket` is in scope. Use `assets/ticket-content.md`: a description (corrected when the user
pasted one, new when they ask for one), development evidence grouped by concern, and three to six test
steps. Less technical than the PR.

## Step 9 — Present the output

Print each text in its own copyable block, in the chat, in this order: commit message (with its
commands), PR description, ticket content. When `Save to` was confirmed, also write the same texts to
that file. The chat copy is never skipped. No attribution line ("Generated with …") in any text, unless
the user asks for it.

Close with a TL;DR of one or two sentences, then at most three attention bullets, most urgent first:
what blocks the commit (files to stage), a ticket key to confirm, pending requirements, the base used,
excluded files. Anything beyond three goes in one extra line. State each note once — not both in the
body and in the bullets. No section-by-section summary or duplicate checklist.

## Rules

- Follow the Language Policy and the repository conventions, in the stated precedence.
- The only Git write is Step 3, after explicit confirmation. Suggested commands are limited to
  `git add -- <paths>` (Step 3, when staging can't run) and `git commit -m` (Step 6).
- Questions: the source question (with the staging question beside it when staging is in scope), and
  the Step 5 why question at most once. Never repeat an answered question or ask an unrelated one.
- Count every commit subject before showing it: 72 characters at most.
- No attribution trailers or lines unless the history uses them or the user asks.
- Never present a file table in a PR description or ticket.
- Never write a validation or test step as "check that it works."
- Keep sentences short. Avoid filler phrases like "it is worth noting" or "it is important to
  mention".
