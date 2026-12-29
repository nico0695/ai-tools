# experimental/

Project-agnostic skills with English descriptions and a small set of natural Spanish aliases.
Activate on an explicit invocation or the specific request described below. Names mentioned in
quotes, documents, examples, or requests to analyze a skill are not invocations.

Suggestions are separate from activation: offer them only when relevant to the current request,
without starting the skill, interrupting the task, or repeating a suggestion already made.

Incubation copies: skills still being built and tested. Validated versions live in
[../stable/](../stable/README.md); a skill is promoted by copying it there, and the two copies are
allowed to diverge. When both exist, the one in `stable/` is the one to install.

Static activation scenarios live in [../evals/trigger-cases.json](../evals/trigger-cases.json).
They record expected routing (`activate`, `suggest`, `none`), not measured activation results.

## [4r-review](./4r-review/SKILL.md)

Risk-tiered 4R review (Risk, Readability, Reliability, Resilience) of a frozen diff, branch, or PR. Triage decides how much review the target deserves - from none (docs-only) to all four lenses plus a refuter pass that corroborates severe inferential findings. Reports in chat; optionally saves a review ledger. Distinct from standard-code-review: triggered explicitly by name, sized by risk instead of a user-chosen depth.

Activate only when explicitly requested as `4r-review`, `4r`, or "revisión 4R".
During a requested code review, suggest once if the already inspected diff exceeds 600 added-plus-deleted
lines or 15 changed files. Neither threshold activates the skill automatically. Count binary files
as files without inventing line counts, and do not broaden inspection just to evaluate the trigger.
The existing internal triage threshold of more than 400 lines remains unchanged; it determines review
depth after activation, not whether to suggest the skill.

## [standard-code-review](./standard-code-review/SKILL.md)

Reviews local commits or branch changes and returns evidence-based findings, each with a suggested fix. Light mode flags critical issues only; deep mode adds cross-module impact, convention checks, and a second pass for side effects that only appear when changes combine.

Activate when explicitly invoked or asked to review code changes in a diff, commits, a branch, or a PR.
An explicitly requested alternative review protocol takes precedence. Reviewing prose or merely
discussing a review does not activate this skill.

## [commit-closer](./commit-closer/SKILL.md)

Turns staged or unstaged changes into 6 commit message options (Conventional Commits), a full PR description with impact analysis, and a manual testing checklist. Generated commits and PR descriptions follow the requested language, then the repository's documented language convention for that artifact, then the user's language. Chat follows the user's language.

Activate when explicitly invoked or asked to write a commit message or PR description.
Suggest when asked to prepare a commit or PR without a specific drafting request.
Generic change analysis does not activate it; drafting does not authorize committing or publishing a PR.

## [doc-writer](./doc-writer/SKILL.md)

Turns the available context - the session, code, a diff, a spec, sources you point at - into a structured Markdown document that is grounded in evidence instead of filled in from plausibility. Picks the document type the situation calls for, uses an editable template from `assets/templates/`, agrees on a plan before writing, adds tables and diagrams only where they carry something prose does not, and validates the result back against the sources. Interactive or auto.

Activate when explicitly invoked or asked to create technical documentation, such as an ADR,
runbook, API reference, or architecture document. Suggest when the user wants technical decisions
or knowledge recorded. Mentioning an ADR or asking to explain a README does not activate it.

## [grill-me](./grill-me/SKILL.md)

Interview that stress-tests your own plan, design, or decision until you and the agent share the same understanding. Asks only the decisions that matter, in dependency order, at most five per round, each with a recommended answer. Looks up facts itself; low-impact decisions are adopted as visible defaults, and "I don't know" makes a decision provisional instead of blocking the interview. Works cold, from an artifact, or mid-session without re-asking what you already decided. Writes nothing - the output is a one-message read-back of what was decided, defaulted, and left provisional.

Activate when explicitly invoked or asked to "grill me", "grillame", "question me about this plan",
"preguntame", or "hazme preguntas" about a plan, design, or decision. Suggest when the user wants to
uncover assumptions or unresolved decisions before acting on a plan. Questions meant for a third party,
a request for an opinion, or an invitation to ask whatever is needed to do a task do not activate it.

## [judgment-day](./judgment-day/SKILL.md)

Adversarial dual review: two blind, independent judges review the same frozen target and convergence decides what counts - both agree = confirmed, one reports = suspect, incompatible claims = contradiction escalated to you. Works on code or on a single document. Ends in exactly APPROVED or ESCALATED. The expensive, opt-in path; never run on a target 4r-review already covered.

Activate when explicitly invoked, requested as "juicio final", or asked for two independent reviewers.
Suggest when the user wants corroboration of a review before a critical decision.
"Judge this" or a generic second opinion does not by itself request two independent reviewers.

## [orca-pr-review](./orca-pr-review/SKILL.md)

Orchestrates the review of a pull request in a separate Orca worktree, without touching the checkout you are working in. Measures the PR and its conflicts with the base, recommends a review protocol, model and effort, and launches the review skill in its own Claude session. It then monitors that session, checks each finding against the code, and drafts the message for the PR. Asks for confirmation before creating anything, before sending the prompt, and before deleting the worktree. Needs Orca and at least one review skill; publishes nothing.

Git is read-only, with these exceptions: it creates and deletes a worktree and its local branch through
Orca, prepares submodules inside that worktree (which can record their URL in the shared `.git/config`),
and may `fetch` the branches of the PR after a separate approval. If Orca keeps the branch, the skill
deletes it only when it has no new commits. It never commits, pushes, merges, or rebases.

Activate only when explicitly invoked or asked to review a PR in a separate worktree or with Orca,
including "revisá este PR en un worktree aparte". A generic review request, a protocol requested by name,
or creating a worktree without a review does not activate it.
There is no contextual suggestion trigger for this skill, because it opens sessions that have a cost.

## [prototype](./prototype/SKILL.md)

Builds throwaway code that answers one design question by running it. Three shapes: a terminal app to drive a state model by hand, several structurally different UI variants on one route, or a one-shot probe against code or an API that already runs. It also tells you when a prototype is not the right instrument.

Activate only when explicitly invoked or asked to build a prototype, including "crear un prototipo".
General testing, exploration, mockups, and requests mentioning only PoC or spike do not activate it.
There is no contextual suggestion trigger for this skill.

## [questionnaire](./questionnaire/SKILL.md)

Turns a decision you cannot resolve alone into a questionnaire for the person who can. Reads the current session or a set of changes to find the open decisions, interviews you briefly about the shape of the problem, and confirms both the structure and the wording before writing anything. Output is a file or chat-ready text, from an editable template in `assets/`.

Activate when explicitly invoked or asked to create a questionnaire, "armá un cuestionario", or
prepare questions for someone else. Suggest when an unresolved decision requires information from
another person. "I don't know" alone is insufficient; interviewing the user about their own plan
belongs to `grill-me`.

## [tech-audit](./tech-audit/SKILL.md)

Read-only technical audit of a JavaScript/TypeScript repository as it stands, not of a change. Discovers the project type and tooling, runs only the project's own safe checks (lint, typecheck, unit tests, dependency audit), ranks hotspots before reading code, and inspects it through three lenses (structure, quality, risk) adapted to frontend, backend, fullstack, library, or static projects. Findings separate what was observed from what is inferred, every one points at evidence, and the scorecard comes last, from ordered rubric tests, with areas it could not evaluate marked as such instead of estimated. Never modifies the audited repository.

Activate when explicitly invoked or asked for a "tech-audit", "auditoría técnica", or to audit a repo or project.
Suggest when the user wants to assess the overall health or quality of a JS/TS repository. Reviewing a diff,
commits, a branch, or a PR belongs to the review skills; a question about a single file does not activate it.

## [resolving-merge-conflicts](./resolving-merge-conflicts/SKILL.md)

Resolves an in-progress merge, rebase, cherry-pick, or revert by tracing what each side was trying to do, instead of picking whichever hunk reads better. Never runs a git write command: it edits the files and hands back the closing command.

Activate when explicitly invoked or asked to resolve conflicts, including "resolver merge" or
"resolver conflictos", with Git context established in the message or conversation.
Explanations, unmerged status output alone, and requests to merge without resolving conflicts
do not activate it.
