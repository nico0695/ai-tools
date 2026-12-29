# Dossier flow

[Overview](../README.md) · [Architecture](./architecture.md) · [User guide](../USER-GUIDE.md)

## From a request to saved work

You ask to find out why the catalog loads slowly and to save it. The unit is created before the code is read, so
an interrupted session leaves the objective and the next step.

```mermaid
flowchart TD
    A[Request to save work] --> B[Run status.mjs]
    B -->|not-initialized| C[Offer init and wait]
    B -->|blocked| D[Do not write, offer doctor]
    B -->|ready or partial| E[Search for a unit with the same objective]
    C -->|Connected| E
    E -->|Found| F[Continue it]
    E -->|Similar one| G[Ask: go on with it or open a related one]
    E -->|None| H[Create the unit and say its path]
    G --> I[Work and keep the unit up to date]
    F --> I
    H --> I
    I --> J[Give the path]
```

Work you did not ask to save stays in the conversation. The agent can propose saving it once.

## Unit states

The state answers one question: who has to take the next step? Each case is in
[structure.md](../skills/dossier/references/structure.md#states).

```mermaid
stateDiagram-v2
    [*] --> active : Open a unit
    active --> waiting : Something from outside is missing
    waiting --> active : There is work for the agent again
    active --> done : You close, confirm or cancel it, or move all of it to another unit
    waiting --> done : You confirm or close it
    done --> active : Reopen
```

## Review rounds

A round is one review of one state of the code. Another review is another round, also of the same commit. The
rules are in [reviews.md](../skills/dossier/references/reviews.md).

```mermaid
flowchart TD
    A[Review and save] --> B[Find or open the unit]
    B --> C[Take the last commit the clone has]
    C --> D{Earlier complete round?}
    D -->|No| E[initial]
    D -->|Yes, new commits| F[follow-up]
    D -->|Yes, same commit| G[blind]
    E --> H[New round folder]
    F --> H
    G --> H
    H --> I[The review skill reviews, or the agent without one]
    I --> J[Keep the original result and record the verdict]
    J --> K[Unit in waiting]
```

Some cases pause before the round is created. If the last reviewed commit is not an ancestor of the new one, as
after a rebase, or the clone does not have it, the agent proposes reviewing the whole PR and waits. If it cannot
know what changed, it asks. It also asks if you say there are corrections and the clone has no new commit.

You can also ask for a type, such as "blind" or "check the corrections". After a follow-up or a blind round, no
earlier finding is left without an answer. Your decisions and the PR comment go beside the original result, which
does not change.

## When the agent asks, stops or writes

A summary. The linked files have the exact rules.

| Request or situation | What you see | Rules |
|---|---|---|
| Save | It writes without asking you to confirm, and gives the path | [Permissions](../skills/dossier/SKILL.md#permissions) |
| Work nobody asked to save | One proposal at most. Without an answer, nothing is written | [Permissions](../skills/dossier/SKILL.md#permissions) |
| `init`, `doctor`, `configure` | Every change is shown, and it waits. `init` and `configure` do not ask again if your request already said everything the proposal needs. `doctor` and moving data from local to shared always wait | [setup.md](../skills/dossier/references/setup.md#rules) |
| "Continue with APP-120" | A summary with options, and it waits | [Continue a unit](../skills/dossier/SKILL.md#continue-a-unit) |
| Several units match | It asks, unless the request or the only open one settles it | [Continue a unit](../skills/dossier/SKILL.md#continue-a-unit) |
| A formal analysis | It waits with a plan, and again before the final document | [analysis.md](../skills/dossier/references/analysis.md#start) |
| Replace a document you already sent | It asks where the original stays | [Replace a document](../skills/dossier/references/analysis.md#replace-a-document) |
| Another session changed the same file | It reads again, and stops if in doubt | [Write without losing the work of others](../skills/dossier/SKILL.md#write-without-losing-the-work-of-others) |
| "What is waiting?" | A list, without a proposal | [reviews.md](../skills/dossier/references/reviews.md#what-is-waiting-and-closing-several) |
| "Let's see the pending reviews" | The list and what it proposes to close, and it waits | [reviews.md](../skills/dossier/references/reviews.md#what-is-waiting-and-closing-several) |
| A question about saved work | `dossier-search` answers and changes nothing, by its own rule | [dossier-search](../skills/dossier-search/SKILL.md) |
| Publish, send, commit or push | It does not do it: that is yours | [Permissions](../skills/dossier/SKILL.md#permissions) |

What was tried, and the cases where the agent did not follow this, are in
[Tested and known limits](../USER-GUIDE.md#tested-and-known-limits).
