# commit-closer — usage

Drafts a commit message, a PR description, ticket content, or any combination, from changes that
already exist. Reads git and the repository's conventions. The only thing it may change is staging the
paths you confirm; you run the commit yourself with the command it gives you.

## When to use it

- You want a commit message, a PR description, or a ticket description with development evidence
  drafted from what you actually changed.
- You want the drafted text to stay readable — what changed and why, not a tour of every file touched.
- You want it to follow the repository's own conventions: ticket placement, language, PR sections.

## When not to

- You want the code itself reviewed. This skill only drafts text about changes that already happened.
- You want it to commit, push, or rewrite history. It never does; it gives you the `git commit`
  command instead. In Codex the text of the skill does not guarantee this: see the
  [known limit](./README.md#known-limit-in-codex).

## How to invoke

Explicit invocation, or a request to write a commit message, a PR description, or ticket content. It
suggests itself — without starting — when you ask to prepare a commit or PR without asking for the text
specifically.

Name the outputs you want ("commit and PR", "PR and Jira", "just the commit"). Without that, it drafts
the commit message and the PR description. Ask it to stage files and it will list the exact paths in
a separate yes/no question and wait for your "yes" — unless the repository forbids agents from staging,
in which case it gives you the `git add` command.

## What you'll be asked

One source question, always, with only the lines that apply:

```
Source: branch fix/x (12 files)  ← proposed
Other sources: staged (3) · working tree (5) · branch + staged (14) · explicit range
Base: origin/release/7.0 (4 commits ahead)
Excluded: dist/bundle.js (generated)
Language: commit EN · PR ES · ticket ES
Ticket: PJS-3448 (from the branch, confirm)
Validation steps in the PR: yes / no
Save to: work/unit-x/delivery.md — yes / no
```

If you asked it to stage, a separate question lists the paths (`src/a.js`, `src/b.js`) with its own
yes / no. Anything you already said shows up as resolved. A second question, only if still needed
after reading the diff, asks why the change was made and what it affects — once. A remaining gap
becomes a stated assumption.

## Minimal example

> "Draft a commit message for this" — staged changes to a checkout flow, repository history in English
> with the ticket as the scope

Full version:

```
feat(SHOP-112): let guests complete checkout without an account

Requiring an account before paying was the main drop-off point in checkout. Guests can now
complete payment directly; the confirmation email offers to register afterwards.
```

```
git commit -m 'feat(SHOP-112): let guests complete checkout without an account' -m 'Requiring an account before paying was the main drop-off point in checkout. Guests can now complete payment directly; the confirmation email offers to register afterwards.'
```

One-line version:

```
feat(SHOP-112): let guests complete checkout without an account
```

```
git commit -m 'feat(SHOP-112): let guests complete checkout without an account'
```

> "Also the PR, in Spanish" — same change, branch against `main`

```
## Qué
- Los invitados pueden terminar el checkout sin crear una cuenta
- El email de confirmación ofrece registrarse después

## Por qué
Pedir una cuenta antes de pagar era el principal punto de abandono del checkout.

## Impacto
- Ahora puede haber órdenes sin usuario; los reportes que cruzan órdenes con usuarios no las cuentan
```

```
TL;DR — checkout no longer requires an account; guest orders need to be accounted for in reports.
- Confirm SHOP-112 (taken from the branch name).
```

---

For the precedence rules, how the base is chosen, the ticket blocks, and why it is shaped this way, see
[README.md](./README.md).
