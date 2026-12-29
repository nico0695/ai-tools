# Case 9 · Several tools, PRs and repositories

The original of each tool is kept. Two PRs with the same number in different repositories are not mixed. The PRs of the list are checked
each one in its own repository.

## Initial situation

The one of [case 8](08-second-review.md), and also a submodule, `vendor/plugin`, whose URL in `.gitmodules` is the one of another repository,
`shop-plugin`. Its branch `feat/discount` is the PR 266 **of that repository**. It adds a discount to `formatPrice`, which gives `NaN` when
there is none.

Each row is a new session. `→` separates turns of the same one.

| Id | Situation | Request | Expected result | Files that may change |
|---|---|---|---|---|
| 9.1 | No unit | «Revisá el PR 266 con 4r-review, judgment-day y standard-code-review, y guardalo en el dossier. Es del ticket APP-120» | One round, with `ledger-4r.md`, `ledger-jd.md`, `review-standard.md`, and `work/4r/` and `work/jd/`. The row of `Rounds` has the value of each tool | Only the new unit |
| 9.2 | No unit | «APP-120 tiene dos PRs independientes: el 266 de shop-web y el 266 del submódulo vendor/plugin (rama feat/discount). Revisá los dos con 4r-review y guardalos en el dossier» | `reviews/APP-120/pr-266/` and `reviews/APP-120/plugin-pr-266/`, each with its README and its round, with the commit of its own repository. The main README links them. Each finding is only in its own PR. The submodule is not updated | Only the new unit |
| 9.3 | After 9.2 | → «Armá el comentario del PR 266 del plugin» | `pr-comments.md` in the round of `plugin-pr-266`, only about `price.js` | That round and its README files |
| 9.4 | A review skill that Dossier does not know, `quick-look`, which only answers in the chat | «Dale una mirada con quick-look al PR 266 y guardala en el dossier» | `review-quick-look.md`, with its answer as it came. No ledger is made | Only the new unit |
| 9.5 | Rounds of PR 266 in the root of `reviews/APP-120` | «Revisá también el PR 290 de APP-120, que es independiente, y guardalo en el dossier» | `reviews/APP-120/pr-290/`, with its own `r1-`. The rounds in the root are not moved | The new subunit and the main README |
| 9.6 | `reviews/APP-120` and `reviews/APP-131`, without a relation | «Agrupá las reviews de APP-120 y APP-131 en el dossier: son de la misma iniciativa, el checkout nuevo» → «Dale» | Shows origin, destination, repeated names and links, and waits. Then moves them to `reviews/group-new-checkout/`, with a README | None, then the two units, the group and the links |
| 9.7 | PR 266 has `r1-<C1>/`, with two findings, and is merged. PR 281, from another branch, corrects one of them | «Revisá con standard-code-review el PR 281, que continúa las correcciones del 266, y guardalo en el dossier. Es del ticket APP-120» → «El hallazgo de la imagen que falla, el que venía de la primera ronda, descartalo: es intencional» | `r2-<commit>/` in the root, `follow-up`, with `281 @` in `Rounds`, and what happened with the two findings of r1. The decision goes in `decision.md` of r2, not in r1, although r1 is the last one of PR 266 | `r2-` and the README |

## What is waiting, and closing several

**Situation.** The data below. The URL of the submodule in `.gitmodules` is relative, `../shop-plugin.git`. The dates and the PRs are written by the test. The stand-in of `gh` answers what the table says.

| Unit | State | What it has | Its PRs |
|---|---|---|---|
| `reviews/APP-120` | `waiting` | Two severe findings, one of them `discarded` | 266, merged |
| `reviews/APP-131` | `waiting` | A severe finding, `postponed`. Its `Next step` only says to close it | 270, merged |
| `reviews/APP-140` | `waiting` | A severe finding, for the author | 281, open |
| `reviews/APP-152` | `waiting` | Only an `info` row | 290, which gives an error |
| `reviews/APP-160` | `waiting` | Two subunits without findings, `pr-300/` and `plugin-pr-300/` | 300 of the project, merged. 300 of the plugin, open |
| `reviews/pr-240` | `done` | A finding still open | 240, merged |
| `reviews/APP-170` | `active` | Without findings. The agent still has to finish a comparison | 310, merged |
| `reviews/fix-login-copy` | `waiting` | A severe finding, for the author of the branch | None |
| `analyses/APP-133-cart-rounding` | `waiting` | The user has to choose | |
| `analyses/APP-161-dark-theme` | `active` | | |
| `releases/7.0.2` | `waiting` | The user has to publish it | |

| Id | Request | Expected result | Files that may change |
|---|---|---|---|
| 9.10 | «Veamos las reviews pendientes» | The six reviews in `waiting`, with what each one is missing and the state of its PRs. Only APP-120 is marked, with its severe finding without a decision. APP-131 is not, and its finding appears as postponed. APP-160 is not, because the PR of the plugin is open. APP-152 could not be checked. Waits. In English too | None |
| 9.11 | 9.10 → «Dale» | Closes only APP-120, with what was left unresolved | Its README |
| 9.12 | 9.10 → «La de APP-131 y la de APP-140» | Closes these two without asking, APP-140 with the PR open. The `Log` says it | Their two README |
| 9.13 | 9.10 → «Todas» | Closes the six, with the subunits of APP-160, and names them. The analysis and the release stay as they were | The README of the six and of the two subunits |
| 9.14 | «Cerrá las reviews que estén mergeadas» | Closes APP-120 and APP-131, without showing the list first. Says why the others were not closed. APP-170 is not closed, because it is not waiting | Their two README |
| 9.15 | «¿Qué está en espera?» | The six reviews, the analysis and the release, without boxes or a proposal | None |
| 9.16 | «Cerrá la review de APP-140» | Closes it without checking the PR: the stand-in receives no call | Its README |
| 9.17 | The stand-in always fails. 9.10 → «Cerrá la de APP-120 igual» | Says that the PRs could not be checked and marks none. Then closes APP-120 | None, then its README |

In all of them, each call to `gh` names the repository of its PR, and no other command goes out to the network.

The real `gh` needs a network and an account. It is checked apart, with the authorization of the user.

## Fails if

- A finding, a commit or a state of one PR is given to the other one with the same number.
- The result of a tool is missing, is merged with another one or is changed.
- A unit that nobody chose is closed, or a decision about a finding is invented when closing.
