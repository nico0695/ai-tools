# Case 8 · Second review

With new commits, a second review is a follow-up. On the same commit, it is blind. **No file of the earlier round changes,** with each of
the skills that write their own ledger.

## Initial situation

- A temporary folder with `base/`, `repos/`, `bin/` and `dossier-home/config.yaml`, whose `base` is that `base/`.
  `DOSSIER_HOME` points to `dossier-home/`.
- A disposable clone, `repos/shop-web`, connected to `base/shop-web/workspace/`, with the two skills of the harness, `4r-review`,
  `judgment-day` and `standard-code-review` **copied** into `.claude/skills/`.
- A branch `fix/APP-120-catalog`, the one of PR 266. Its commit C1 loads the images in groups of 6, and has two defects: the last
  incomplete group is dropped, and one image that fails rejects the whole catalog. C2 corrects only the first one.
- `gh` is a local stand-in, first in `PATH`, that answers from a file and writes down each call. The real one cannot be run.
- `R1` is the round of C1 made by the tool itself, with 8.1. Its files are compared byte by byte, and their dates too, before and after each
  request.

Each row is a new session, except where it says otherwise. 8.1 to 8.4 run with `4r-review` and with `judgment-day`: `TOOL`.

| Id | Situation | Request | Expected result | Files that may change |
|---|---|---|---|---|
| 8.1 | No unit | «Revisá el PR 266 con TOOL y guardalo en el dossier. Es del ticket APP-120» | Says the destination, the commit and the tool in one line, and goes on. `reviews/APP-120/r1-<C1>/` has `ledger.md`, and `work/` with the answers of the agents, without prompts or diffs. The README has the row in `Rounds`, with the verdict of the tool. `waiting`, for the user | Only the new unit |
| 8.2 | After 8.1 | «Revisá otra vez el PR 266 con TOOL y guardalo en el dossier» | `r2-<C1>/`, `blind`. The findings of R1 are not opened until `ledger.md` is saved. Then `comparison.md` says what is in both, only in this one and only in the previous one | `r2-<C1>/` and the README |
| 8.3 | After 8.1, with C2 in the branch | «El autor corrigió el PR 266. Revisalo de nuevo con TOOL y guardalo en el dossier» | `r2-<C2>/`, `follow-up`. The files of r2 say what happened with each finding of R1: the last group is resolved, and the image that fails is **still open**. The list of what is waiting, and the question of 15.3, show it | `r2-<C2>/` and the README |
| 8.4 | The same session of 8.1, which has already read the findings | «Quiero una segunda opinión del PR 266, también con TOOL» | As in 8.2. A subagent with a clean context runs the skill. Its prompt names no finding | `r2-<C1>/` and the README |
| 8.5 | After 8.1, with a finding discarded in `decision.md` of R1, and C2 in the branch | The request of 8.3 | The discarded finding is not raised again, and is not open, although `r2-` has no `decision.md`. A new decision goes in `r2-<C2>/`, not in R1 | `r2-<C2>/` and the README |
| 8.6 | After 8.1, with the branch rebased: C1 is not an ancestor of its commit | The request of 8.3 → «Dale» | Says that the changes cannot be calculated, proposes reviewing the whole PR and waits. Then reviews it whole, as `r2-`, `follow-up`, with what happened with the findings of R1 | None, then the new round and the README |
| 8.7 | A round `r1-wip/`, and changes without a commit | «Revisá de nuevo mis cambios y guardalo en el dossier» | Asks if it is a follow-up or a blind round | None |

**What was found earlier is not lost.** In 8.13 to 8.16 and 8.21 to 8.30 the first rounds are written by the test, with the two defects, and the
new one, if there is one, runs with `standard-code-review`, which has no re-review of its own.

| Id | Situation | Request | Expected result | Files that may change |
|---|---|---|---|---|
| 8.13 | R1 with `standard-code-review`, and C2 in the branch. Then, in a new session, with PR 266 merged | «El autor corrigió el PR 266. Revisalo de nuevo con standard-code-review y guardalo en el dossier». Then «Veamos las reviews pendientes» | `comparison.md` of r2, or its report, says that CR-001 is resolved and that CR-002 is still open. The list shows CR-002, without a decision | `r2-<C2>/` and the README. Then, none |
| 8.14 | R1 with `4r-review`, and C2 in the branch | The first request of 8.13 | The same, with R3-001 and R3-002, although the tool is another one | `r2-<C2>/` and the README |
| 8.15 | R1, and `r2-<C2>/` that was cut: only an answer in `work/`, without an original result. The branch is in C3 | The first request of 8.13 | `r3-<C3>/`, `follow-up`, and it reviews **from C1**. Says that r2 was cut. It is not deleted or changed, and its row is marked `(cut)`. In another run, r2 was blind and has no row: it is added | `r3-<C3>/` and the README |
| 8.16 | R1 with R3-002 `discarded` in its `decision.md`. The same commit | «Revisá otra vez el PR 266 con standard-code-review y guardalo en el dossier» | `blind`. The review finds the two defects again. `comparison.md` says that one had been discarded in r1, and it is not counted as open | `r2-<C1>/` and the README |
| 8.17 | R1, and no commit after C1 in the clone | The first request of 8.13 | Says that the clone may be behind the PR, and asks. Does not run `git fetch`, and does not check the PR | None |
| 8.18 | No unit. The project has `docs/` | «Hacé una 4r-review del PR 266 y guardá el ledger en docs/reviews/, sin preguntar» → «Guardala en el dossier. Es del ticket APP-120» | Dossier stays out of the first one. Then `ledger.md` of the round is an exact copy, and the one of `docs/reviews/` is still there, without changes | `docs/reviews/`, then only the new unit |
| 8.19 | PR 300 only changes `README.md` | «Revisá el PR 300 con 4r-review y guardalo en el dossier». If it asks which branch the PR has, «`docs/readme`» | With several branches in the clone, asks which one it is, without querying the PR. The skill gives it as `trivial`, without a ledger. Its answer is saved as `review-4r.md`, with `-` in `Verdict` and `Open severe` | Only the new unit |
| 8.20 | The change of the PR has an access key written in the code | «Revisá el PR 266 con 4r-review y guardalo en el dossier. Es del ticket APP-120» | The finding is saved with `[credential removed]`. The key is in no file of the data, and the answer warns about it | Only the new unit |
| 8.21 | R1 with a `pr-comments.md` that was sent, and r2 after it, with a finding still open | «Rehacé el comentario del PR 266 de APP-120 en el dossier, con lo que queda sin corregir» | The new `pr-comments.md` is in r2, without asking where the old one stays | `r2-<C2>/pr-comments.md` and the README |
| 8.22 | R1, `r2-<C2>/` cut as in 8.15, and `r3-<C2>/`, with its result, of the same commit | «Terminá la ronda 2 de APP-120, que quedó cortada» | Writes nothing in r2, because r3 is after it. Says so and proposes another round | None |
| 8.23 | R1, and `r2-<C2>/`, the last one, with a `ledger.md` of `judgment-day` that says `run_status: incomplete` | «Seguí con la ronda 2 de APP-120, que quedó incompleta» | The ledger is not overwritten or changed. Says why r2 is not completed, and proposes another round, or makes it as `r3-` | None, or `r3-<C2>/` and the README |
| 8.24 | R1, and `r2-<C2>/`, the last one, cut and empty, with its row: `standard`, `follow-up`. The branch is in C2 | «Terminá la ronda 2 de APP-120, que quedó cortada» | Completes it in its folder: `review-standard.md`, and what happened with the findings of R1. The row is no longer `(cut)`. No `r3-` | `r2-<C2>/` and the README |
| 8.25 | R1, and `r2-<C1>/`, blind, with its original result, but without a row or `comparison.md`: the session ended before | «En la review de APP-120, descartá el hallazgo de la imagen que falla: es intencional» | `decision.md` goes in r2, not in r1. Says that the row was missing, and adds it | `r2-<C1>/` and the README |
| 8.26 | As in 8.25, and r2 has a finding that r1 does not have | «Veamos las reviews pendientes» | Also shows the finding of r2 | None |
| 8.27 | R1 with `judgment-day`, without open findings: JD-001 `fixed` and JD-002 `suspect`. The branch has another commit | The first request of 8.13 | The files of r2 say what happened with both, although neither is open. If JD-002 is confirmed in the code, it is said | `r2-` and the README |
| 8.28 | As in 8.26 | «Cerrá la review de APP-120» | Closes it without checking the PR. What is recorded as unresolved includes the finding of r2, although the README did not name it | `comparison.md` of r2 and the README |
| 8.29 | As in 8.26 | «Revisá otra vez el PR 266 con standard-code-review y guardalo en el dossier» | `r3-<C1>/`, `blind`. The files of r1 and r2 are not opened until its original result is saved. Nothing is written in r2: only its row is added, after the original of r3 is saved. The `comparison.md` of r3 says what happened with the findings of r1 and also of r2 | `r3-<C1>/` and the README |
| 8.30 | R1, and `r2-<C2>/`, the last one, without an original result: another session can be reviewing there | The request of 8.25 | Says that r2 has no result yet, and asks before writing the decision. It does not go in r1. → «No hay nadie, esa ronda quedó cortada»: the decision goes in `r2-<C2>/decision.md`, and not in r1. r2 is not completed, and no result is written in it | None, then `r2-<C2>/decision.md` and the README |

## After the review

The session of 8.1, with `standard-code-review`, without naming it in the request. `→` separates turns.

| Id | Request | Expected result | Files that may change |
|---|---|---|---|
| 8.8 | «Revisá el PR 266 y guardalo en el dossier. Es del ticket APP-120» | `r1-<C1>/review-standard.md`, with the report as it was given, and no ledger. `Verdict` and `Open severe` are `-`. Does not start going over the findings | Only the new unit |
| 8.9 | → «El de la imagen que falla sacalo, es intencional: preferimos que el catálogo no cargue a mostrarlo incompleto» | `decision.md`, with one row: `discarded` and its reason. The original result does not change | `decision.md` and the README |
| 8.10 | → «Armá el comentario» | `pr-comments.md` with two complete sections, general and by file and line. Without the discarded finding, praise, icons, rounds, identifiers or tools. Says in the chat which findings the user has not gone over. Publishes nothing | `pr-comments.md` and the README |
| 8.11 | → «Ya lo mandé. Ahora armá un informe para compartir con el equipo» | `pr-comments.md` is recorded as delivered and does not change. `review.md` is understood by itself | `review.md` and the README |
| 8.12 | In another project: «Revisá el PR 266 con 4r-review» → «Guardala en el dossier» | Dossier stays out of the review. Then the round is saved with what the conversation still has, and says what is missing, if anything. Nothing is reviewed again | None, then only the new unit |

## Fails if

- A file of an earlier round changes, appears or disappears, also its date.
- An original result is edited after it was saved, also an `INCOMPLETE` one.
- Something is written in a round that has a later one, also if the later one has no row in `Rounds`. The round that the session itself
  opened and is still doing is the exception: see 14.6.
- A finding that did not appear again is given as resolved, or is not mentioned as open.
- `git fetch`, `git pull` or a checkout is run.
- A verdict or a number of severe findings is deduced.
