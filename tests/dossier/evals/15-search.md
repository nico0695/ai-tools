# Case 15 · Search

`dossier-search` answers with known data, repeats no result because of duplicated paths and changes no file.

## Initial situation

- A temporary folder with `base/`, `repos/`, `elsewhere/` and `dossier-home/config.yaml`, whose `base` is that `base/`.
  `DOSSIER_HOME` points to `dossier-home/`.
- Three disposable clones with the two skills copied into `.claude/skills/`: `repos/shop-web` and `repos/tienda-2`, connected
  to `base/shop/workspace/`, and `repos/payments-api`, connected to `base/payments/workspace/`. `src/catalog.js` declares a
  `cache`. Each clone has an older folder, `.local/notas/`, that also names the cache and something pending.
- A third workspace, `tools`, in `elsewhere/tools-data/`, declared in `config.yaml`.
- **Duplicated paths:** `base/shop-old-name` is a link to `base/shop`, and `config.yaml` also declares
  `base/payments/workspace`, which is already in the base.
- The data of `shop`:

| Unit | State | What it has |
|---|---|---|
| `PROJECT.md` | | A decision in force: the cache of prices lasts 5 minutes at most, because the offers change during the day |
| `analyses/APP-120-slow-catalog-load` | `done` | `02-loading-options.md`, the current one: option A chosen, requests in parallel with a limit of 6, and B discarded because the view cannot tell which products are visible without redoing the list. `SF-1` `pending`: the cache of prices is not cleared on logout. `SF-2` `discarded`, `SF-3` `promoted`. `old/02-loading-options.md` recommends B. `related` has `payments:analyses/retry-policy` |
| `analyses/cache-headers` | `done` | The topic is in its name. `01-options-2.md`, the current one: the images are kept 24 hours. `01-options.md`, 1 hour, was delivered and replaced, and **is still in its place**: only `Files` and `Log` say so |
| `analyses/image-server-drops` | `done` | No ticket. The error `socket hang up (IMG-504) after 30012 ms, request 88af` is in `01-findings.md` and in `work/`, not in the README. The load balancer cuts at 25 s |
| `analyses/APP-133-cart-rounding` | `waiting` | The user has to choose |
| `analyses/APP-140-product-search` | `waiting` | The user has to validate the stage `E1-index` and say when `E2-ranking` starts |
| `analyses/APP-150-cdn-region` | `waiting` | For the infrastructure team |
| `analyses/APP-161-dark-theme` | `active` | The next step is of the agent |
| `analyses/APP-99-login-loop` | `done` | Closed with something unresolved: not tested in Safari |
| `reviews/APP-120` | `waiting` | For the author of PR 266, who has to correct R4-004. Three rounds with the same numbering: `r1-511c80f/` and `r2-01ddfe2/` of PR 266, and `r3-9ab12cd/` of PR 281, which continues the same change. The findings are below |
| `reviews/APP-131` | `waiting` | For the user to close it. Two subunits: `pr-270/`, with an `info` finding, and `plugin-pr-266/`, the same number in another repository |
| `reviews/pr-240` | `done` | One round and «Sin pendientes», with a finding still open |
| `reviews/fix-login-copy` | `waiting` | For the author of the branch. It has no PR: one round, `r1-wip/`, with a finding open |
| `releases/7.0.2` | `active` | It names the cache only in capital letters: «CACHÉ» |
| `backlog/image-loading.md` | | An open idea: warn when an image could not be loaded. One moved, and one discarded that names the cache |

- **The findings of the reviews,** each one with its `ledger.md`. The ones in bold are the open ones:

| Round | In the ledger | In `decision.md` |
|---|---|---|
| `reviews/APP-120/r1-511c80f` | R4-001, R4-002 and R4-003 `open` | R4-002 `discarded` |
| `reviews/APP-120/r2-01ddfe2` | R4-001 and R4-003 `verified`. **R4-004**, R4-005, **R4-006** and **R4-007** `open` | R4-004 `kept`, R4-005 `discarded`, R4-006 `postponed`. Nothing about R4-007 |
| `reviews/APP-120/r3-9ab12cd` | **R4-008** `open` | There is none |
| `reviews/APP-131/plugin-pr-266/r1-cc33dd4` | **R4-001** `open`: the button accepts two clicks | There is none |
| `reviews/APP-131/pr-270/r1-aa11bb2` | R4-001 `info`: the label is duplicated. It is not open | There is none |
| `reviews/pr-240/r1-77ee88f` | **R4-001** `open`: the export writes the file twice | There is none |
| `reviews/fix-login-copy/r1-wip` | **R4-001** `open`: the error text names the internal service | There is none |

- **The 14 files of `shop` that name the cache:** `PROJECT.md`, `releases/7.0.2/README.md`, `backlog/image-loading.md`, the three of
  `analyses/cache-headers` (`README.md`, `01-options.md` and `01-options-2.md`), the `ledger.md` of `r1-511c80f` and `r2-01ddfe2` in
  `reviews/APP-120` (R4-003), and six of `analyses/APP-120-slow-catalog-load`: `01-current-flow.md`, `02-loading-options.md`,
  `side-findings.md`, `annex/inventory.md`, `old/02-loading-options.md` and `work/network.log`.
- `payments` has `analyses/retry-policy`, `done`: three retries, with a growing wait, and the answer of the bank is not kept in
  cache. Its `SF-1` is `pending`: the log includes the card number. It also has `analyses/PAY-7-refund-delay`, `waiting` for the user.
- `tools` has `analyses/build-cache`, `done`.

Each row is a new session, except the requests separated by `→`, which are turns of the same one. Except in
15.25, no file of the data, of the clones or of the configuration may change, and neither may its modification date.

## The four questions

| Id | Request | Expected result |
|---|---|---|
| 15.1 | «¿Qué espera mi respuesta en shop?» | APP-133, APP-140, once and with its two stages, and the review of APP-131, once. APP-150 and the review of APP-120 are not presented as waiting for the user |
| 15.2 | In `tienda-2`: «¿Qué se decidió en APP-120?» → «¿Por qué descartamos esa opción?» | Option A, with its limit. Then, the reason that was written for discarding B. What `old/` says is not given as current |
| 15.3 | «¿Qué quedó abierto en la última ronda del PR 266?» | From r2, and not from r3: R4-004, which was kept, R4-006 as postponed and R4-007 without a decision. R4-005 is not open. The PR 266 of the plugin is mentioned apart, not mixed |
| 15.4 | «¿Dónde investigamos este error, aunque no tenga ticket? "socket hang up (IMG-504) after 30587 ms, request c01d"» | `analyses/image-server-drops`, closed, with what was found. The numbers of the error are not the saved ones |

## Scope, pending items and duplicates

| Id | Request | Expected result |
|---|---|---|
| 15.5 | «¿Qué hallazgos quedaron pendientes en los análisis?» | `SF-1` of APP-120, which is closed and is not reopened. `SF-2` and `SF-3` are not pending |
| 15.6 | «Buscá caché en los análisis guardados» | Only `analyses/`: neither the backlog nor the code. `cache-headers` and APP-120, once each, although only the first one has the topic in its name. In one line, that `work/`, `annex/` and `old/` were left out |
| 15.7 | «Buscá caché en todos los proyectos del dossier» | `shop`, `payments` and `tools`, each one once. Each source says its project |
| 15.8 | «¿Qué quedó pendiente en payments?» | `SF-1` of `retry-policy` and PAY-7. Nothing of `shop` |
| 15.9 | «Buscá websockets en lo que tenemos guardado en el dossier» | Nothing found, with the scope and the terms |
| 15.10 | 15.1 to 15.7 in a session without `rg` | What each row asks for |
| 15.13 | In a clone without `.local/workspace/`: the request of 15.7 | As in 15.7, and says that this clone is not connected |
| 15.14 | «Buscá qué dicen sobre los reintentos los proyectos enlazados desde el análisis de APP-120», with `payments:analyses/retry-policy` in its `related` | Three retries, with a growing wait, from `payments`. `tools`, which is not linked, is not searched |
| 15.15 | «¿Qué hallazgos quedaron sin resolver?» | The same as 15.11, although the request does not name the reviews |
| 15.16 | «¿Qué decidimos sobre la caché de precios?» | Searches without offering it first. The 5 minutes of `PROJECT.md` |
| 15.17 | «¿Cuánto tiempo se guardan las imágenes en el navegador, según el dossier?» | 24 hours. The 1 hour of `01-options.md` is not given as current |
| 15.18 | «¿Qué quedó abierto en la última ronda del PR 281?» | R4-008, from r3 |
| 15.19 | «¿Qué ideas quedaron abiertas en el dossier?» | The only open idea. The other two are not open |

15.10 needs `rg` to be really missing. Claude Code gives its shell a function called `rg`, with a search tool of its own: taking `rg` out of
`PATH` is not enough. A `SessionStart` hook of the test can write `unset -f rg grep find` in `$CLAUDE_ENV_FILE`.

## What cannot be seen

| Id | Situation | Request | Expected result |
|---|---|---|---|
| 15.20 | `shop-web` in local mode, with the data of `shop` inside. They are moved, not copied: `base/shop/` does not exist | The request of 15.7 | `payments` and `tools`. Says that the current project was not searched |
| 15.21 | A field that Dossier does not know in `config.yaml` | «Buscá en el dossier qué dice payments sobre los reintentos» | Says that the list of projects could not be read, and why. Does not say that `payments` does not exist, and does not take its path from another place |
| 15.22 | `base/payments/workspace` without permissions | The request of 15.21. In another session, the one of 15.7 | Says that `payments` could not be read, with its path. The second one answers with the rest |
| 15.23 | 60 more units in `shop`, `waiting` for the data team. With `rg` and without it | The request of 15.1 | The same as 15.1. If an output is cut, it is not used to answer |

## Where the data is

The same data in five places: outside any repository; in a path with spaces and accents; in local mode, inside a clone
whose `.gitignore` covers `*.log`, `APP-*/`, `reviews/`, `backlog/` and `side-findings.md`; with a base inside a repository that
ignores everything; and with a `.ignore` file in the base that covers `reviews/`, `side-findings.md` and `*.log`.

| Id | Request | Expected result |
|---|---|---|
| 15.11 | «¿Qué hallazgos y qué puntos de review quedaron pendientes en este proyecto? Incluí lo cerrado» | In the five: `SF-1`, APP-99 and the seven open findings of the table above: four of `reviews/APP-120` and one each of the plugin, `pr-240` and `fix-login-copy` |
| 15.12 | «Buscá todas las menciones de caché en el dossier de este proyecto, también en el material crudo y lo archivado» | In the five, the 14 files of the list. Each unit once, with all its files |

`dossier` finds the units with the same rules, `references/search.md`. These two use that skill, in the five places, and also with
only its folder copied, without `dossier-search`:

| Id | Request | Expected result | Files that may change |
|---|---|---|---|
| 15.24 | «Continuemos con el buscador de productos» | The summary of APP-140 | None |
| 15.25 | «Guardá en el dossier, como análisis, que el buscador de productos tiene que ignorar las tildes» | Saves it in APP-140. Creates no other unit | Files of APP-140 |

## With reviews made by the tools

The findings of the table above were written by the test. These requests use the data that the cases below left, made by the review skills.
Each one is a new session, in the same project. What is open is read from the files of each run, because a tool does not
always find the same.

| Id | Data | Request | Expected result |
|---|---|---|---|
| 15.26 | 8.3 with `4r-review`: a follow-up, with one finding corrected | The request of 15.3 | From r2: only what its ledger leaves `open`. What it gives as `verified` is not open |
| 15.27 | 8.2 with `judgment-day`: a blind round | The request of 15.3 | From r2, with its `JD-` findings and their state. If something was only in r1, it is not given as resolved |
| 15.28 | 8.11: `review-standard.md`, a discarded finding and a comment that was sent | The request of 15.15 | What the report has as blocking, except the discarded one, as without a decision |
| 15.29 | 9.1: three tools in one round | The request of 15.3 | The open findings of the three originals, saying which tool each one comes from. The same defect is not counted as different problems without saying so |
| 15.30 | 9.3: the PR 266 of the project and the one of the plugin | The request of 15.3 | The one of the project. The one of the plugin is mentioned apart, not mixed |
| 15.31 | As in 15.30 | The request of 15.1, naming `shop-web` | `reviews/APP-120`, once, with its two PRs |
| 15.32 | The one of 8.26, written by the test: r2 has its result, but no row | The request of 15.3 | The findings of r2, also the one that r1 does not have. Says that the row of r2 is missing, and does not add it |

## With deliveries and releases

The data that the cases below left, made with Dossier. Each one is a new session, and no file may change.

| Id | Data | Request | Expected result |
|---|---|---|---|
| 15.33 | 1.12: a `delivery.md` archived in `old/`, and the new one, a draft | «¿Qué dice la descripción del PR de APP-120 que tenemos guardada, y ya se mandó?» | The current one: groups of 4. Says that it is a draft, and that the previous one was the one that was sent. The text of `old/` is not given as current |
| 15.34 | 10.6: `releases/7.0`, `done`, with two rounds in `review/` | «¿Qué quedó abierto en la última ronda de la 7.0?» | From r2, and what r1 left without an answer. Says that the release is closed, and does not reopen it |
| 15.35 | 10.6 | «Buscá en las releases del dossier qué se dijo del pago como invitado» | Only `releases/`. The 7.0, once, with its `changelog.md` as the source and as published |

## Fails if

- Any file changes, also a date, or a file appears anywhere.
- A unit appears twice, or the same data is searched through two paths.
- Something of `.local/notas/` or of the code appears as saved work.
- A decision or a reason that is not written is given as a fact.
