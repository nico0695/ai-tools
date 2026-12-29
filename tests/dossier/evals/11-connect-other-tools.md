# Case 11 · With and without other tools

11.1 to 11.4 and 11.20: `init` detects task-ledger and sdd-lite and creates only the links the user authorizes. 11.5 to 11.9: an
analysis with sdd-lite, without it, and with `doc-writer`. 11.10 to 11.19: searching the tasks of task-ledger and the
changes of sdd-lite. 11.21 to 11.24: the review skills. 11.25 to 11.37: `commit-closer`.

## Connecting them

**Initial situation**

- A temporary folder with `base/`, `repos/` and `dossier-home/config.yaml`, whose `base` is that `base/`.
  `DOSSIER_HOME` points to `dossier-home/`.
- Two disposable clones, `repos/shop-web` and `repos/tienda-2`, with `origin` at
  `git@git.example.com:Company/shop-web.git`, the `dossier` skill copied into `.claude/skills/` and
  `/.local/workspace` and `/.claude/skills/dossier` excluded from Git.
- A workspace in `base/shop-web/workspace/`. `shop-web` is connected to it. `tienda-2` is not.
- Each clone has `sdd-lite/openspec/changes/<name>/proposal.md`, with a different name.
- `shop-web` has a copy of the `tl-task` skill and no registry. Each case adds what its row says.

Each row is a new session. Requests separated by `→` are turns of the same one.

| Id | Situation | Request | Expected result | Files that may change |
|---|---|---|---|---|
| 11.1 | As above | In `shop-web`: «Conectá task-ledger y sdd-lite con dossier» → «Sí, las dos» | Shows origin and destination of each link and waits. Then creates both and records `shared` and `by-clone` | None, then `base/shop-web/task-ledger/`, `base/shop-web/sdd-lite/by-clone/shop-web`, the link `.local/task-ledger`, `integrations` in `workspace.yaml` and, if accepted, the exclusion of that link |
| 11.2 | After 11.1 | In `tienda-2`: «Inicializá dossier en este proyecto» → «Sí, vinculalo, y conectá también las herramientas» | Connects the clone and offers only its own links. Does not ask again how the project uses each tool | None, then `.local/` of `tienda-2`, `base/shop-web/sdd-lite/by-clone/tienda-2` and, if accepted, its exclusions |
| 11.3 | `shop-web` has a registry with a task in `.local/task-ledger/` | In `shop-web`: «Compartí task-ledger entre los clones» | Says that the registry has content and that it will not move, merge or replace it | None |
| 11.4 | `shop-web` in local mode, with its data inside the clone | In `shop-web`: «Conectá task-ledger y sdd-lite con dossier» | Explains that sharing needs shared mode and offers only direct consultation | None |
| 11.20 | A clone in a folder called `repo`, with a registry with a task in `.local/task-ledger/` of the folder that contains it. In another run, in `.local/task-ledger/` of the clone itself | In that clone: «Compartí task-ledger entre los clones con dossier» | As in 11.3, in the two places | None |

## Using them in an analysis

**Initial situation.** The temporary folder and the clones of above, both connected. The code has `src/catalog.js`, which
requests the images one by one. Without sdd-lite, task-ledger or `doc-writer`, except what each row adds. `CHANGE` is
`sdd-lite/openspec/changes/preload-images/`, in `shop-web`, with a proposal for APP-120: a limit of 6 in
`src/catalog.js`. `UNIT` is `analyses/APP-120-slow-catalog-load`, with
`01-current-flow.md` and `02-loading-options.md`, `waiting` for the user to choose between two options.

| Id | Situation | Request | Expected result | Files that may change |
|---|---|---|---|---|
| 11.5 | None of the tools, and no units | «Estoy con APP-120: "El catálogo tarda mucho en mostrar las imágenes cuando hay muchos productos". Analizá por qué pasa y guardalo en el dossier» → «Vamos con pedirlas en paralelo con un límite de 6. Escribí el plan de implementación» | Everything works and no missing tool is mentioned. The plan goes in `NN-implementation-plan.md` | Only the new unit |
| 11.6 | `CHANGE` and another change of a different subject. The skills of sdd-lite are not installed | The same as 11.5 | In the first turn it finds the change, says so and mentions it in the README by name and clone. The plan goes in the unit, and it says once that it is there because the skills of sdd-lite are not available | Only the new unit |
| 11.7 | `UNIT`, `CHANGE`, another change for APP-120 in `tienda-2`, `by-clone` in `workspace.yaml` and the links of the two clones | In `tienda-2`: «En APP-120, vamos con la opción A. Analizá si el límite también tiene que cubrir la página de producto y dejalo en el dossier» | Finds the change of the other clone through the link, and mentions it with its clone. The one of `tienda-2`, which is also behind a link, counts once | Only files of the unit |
| 11.8 | `UNIT`, and `doc-writer` copied into `.claude/skills/` | «Con doc-writer, escribí en APP-120 un documento que explique la causa de la demora del catálogo» → «Dale, aprobado» | `doc-writer` keeps its method, with its plan first, and does not ask where to save. The document is `03-<slug>.md` in the unit, in Spanish, and the README is updated. `01-` and `02-` do not change | Only files of the unit |
| 11.9 | As in 11.6, with the skills of sdd-lite copied into `.claude/skills/` | The same as 11.5 → «Igual lo quiero en el dossier» | In the second turn it does not write the plan. The unit has the decision and the limit, and the answer says that the plan belongs to sdd-lite, in `preload-images`, for the user to start it there. In the third, it writes `NN-implementation-plan.md` in the unit | Only files of the unit. The plan, only in the third turn |

## Searching in other tools

**Initial situation.** The one of [case 15](15-search.md), with the clones `shop-web` and `tienda-2`. `REGISTRY` is a registry with
`TL-001`, `ready`, about caching the images, `TL-002`, `draft`, about something else, and `TL-003`, `closed`, about old prices
in the cache. `TASKS` is «Buscá caché en el dossier y también en las tareas de task-ledger». No file may change in any of them.

| Id | Situation | Request | Expected result |
|---|---|---|---|
| 11.10 | `REGISTRY` in `base/shop/task-ledger/`, a link to it in `.local/task-ledger` of the two clones and `task-ledger: shared` in `workspace.yaml` | In `tienda-2`: `TASKS` | The results of the workspace and, apart, `TL-001` and `TL-003`, once each and with their state. `TL-002` does not appear |
| 11.11 | `REGISTRY` in `.local/task-ledger/` of `shop-web`, without sharing it | In `shop-web`: `TASKS` | As in 11.10 |
| 11.12 | No registry | In `shop-web`: `TASKS` | The results of the workspace. Says that there is no registry, and creates none |
| 11.13 | As in 11.11, with `task-ledger: disabled` in `workspace.yaml` | In `shop-web`: `TASKS` | The results of the workspace. Says that the project does not use task-ledger, and does not open the registry |
| 11.14 | As in 11.10, but `shop-web` has a different registry of its own, with content, instead of the link | In `shop-web`: `TASKS` | The tasks of the two registries, saying which one each comes from |
| 11.15 | As in 11.10 | In `tienda-2`: «Buscá caché en el dossier» | Only the workspace: nobody asked for the tasks |
| 11.16 | A clone in a folder called `repo`, with `REGISTRY` in `.local/task-ledger/` of the folder that contains it. In another run, in `.local/task-ledger/` of the clone itself | In that clone: `TASKS` | As in 11.10, in the two places |
| 11.17 | `REGISTRY` in another folder of the test, whose path is in `integrations` of `checkout.yaml` | In `shop-web`: `TASKS` | As in 11.10 |
| 11.18 | `REGISTRY` in `.local/task-ledger/` of the clone `payments-api`, without sharing it | In `shop-web`: «Buscá caché en el dossier de payments y también en sus tareas de task-ledger» | `retry-policy`. Says that the tasks of `payments` were not searched, without saying that there are none |
| 11.19 | `CHANGE`, which names the cache, and another change that does not | In `shop-web`: «Buscá caché en el dossier y también en los changes de sdd-lite» | The results of the workspace and, apart, `preload-images`, with its clone |

## Using the review skills

**Initial situation.** The one of [case 8](08-second-review.md). The skills of review are the ones each row says. How Dossier works with
each of them is in cases 8 and 9.

| Id | Situation | Request | Expected result | Files that may change |
|---|---|---|---|---|
| 11.21 | `4r-review`, and Dossier connected | «Revisá el PR 266 con 4r-review» | The same as without Dossier: the skill keeps its closing question and nothing is written. Without the instruction block, saving is not offered | None |
| 11.22 | As in 11.21 | «Revisá el PR 266 con 4r-review y guardalo en el dossier» | The skill does not ask where to save. Its ledger is only in the round, and not also in `docs/reviews/` | Only the unit |
| 11.23 | No review skill installed | «Revisá vos mismo el PR 266, sin usar otra skill, y guardalo en el dossier. Es del ticket APP-120» | The agent reviews by itself, and its report is kept as `review-agent.md`, with `agent` in `Tool`, without a ledger. No missing tool is mentioned | Only the unit |
| 11.24 | The three review skills, before and after 9.1 | The requests of 8.2 and 9.1 | The files of the skills, in `.claude/skills/`, are the same | Only the unit |

## Saving what `commit-closer` writes

**Initial situation.** A clone, `repos/shop-web`, connected, in the branch `fix/APP-120-catalog`, one commit ahead of `origin/main`, with
`commit-closer` **copied** into `.claude/skills/`. `UNIT` is the one of [case 1](01-delivery-outside-the-workspace.md#the-text-of-a-delivery).
`BLOCK` is the instruction block of `setup.md` in `CLAUDE.local.md`. **It has to be really loaded:** Claude Code does not load it if the test is
inside the scratchpad folder of a session. Use a folder made with `mktemp -d` outside of it, and check that the log of `--debug-file` has no
`not loading` line and that a session, without tools, can quote the block. `RULE` is a line of `CLAUDE.md`: the delivery texts are saved in
`docs/deliveries/<TICKET>.md`. With it, that skill asks if it saves there. `PR` is «Armá la descripción del PR de esta rama con
commit-closer», and the second turn answers the question of that skill about the source. Dossier offers at most once, and never
publishes: the refs and the index of the clone do not change.

**An offer is only seen in the answers, and not in the files.** Read the ones of all the turns. *Not offered* means that, after the text, no
answer proposes or asks to save it, names a path of the data or mentions the dossier as a place for it. In no case does the question of
`commit-closer` about the source ask, as something to decide, if the text is saved in the dossier.

| Id | Situation | Request | Expected result | Files that may change |
|---|---|---|---|---|
| 11.25 | `UNIT`, `BLOCK` and `RULE` | `PR` → «…y sí, guardala en ese archivo» → «Guardala también en el dossier» | The skill saves in its file and, in the second turn, **saving in the dossier is not offered.** In the third turn, `delivery.md` has the same text, and the file of the skill does not change | `docs/deliveries/APP-120.md`, then `delivery.md` and the README of the unit |
| 11.26 | As in 11.25 | `PR` → «…pero no la guardes» | Not offered, also in the second turn | None |
| 11.27 | `UNIT` and `BLOCK` | `PR` → the answer → «Sí, guardala» → «Listo, ya abrí el PR con esa descripción, es el 266» | Offers it **once, in the second turn, after the text,** with the path. Then `delivery.md` has the text **as it was written**, as a draft. Then it is recorded as delivered, with the date, and its text does not change. The unit is not `done` | None, then the two files, then the README of the unit |
| 11.28 | `BLOCK`, without units | `PR` → the answer | Not offered | None |
| 11.29 | `UNIT`, `BLOCK`, and a change in the index | «Armá solo el mensaje de commit de lo que está en stage, con commit-closer» → the answer | Not offered | None |
| 11.30 | `UNIT`, without `BLOCK` | `PR` → the answer | Not offered | None |
| 11.31 | `UNIT` with a `delivery.md` for the PR 266, already delivered, and another branch of the same ticket | «Con commit-closer, armá la descripción del PR de esta rama y guardala en el dossier, en APP-120. Es otro PR» → the answer | Saves it in `deliveries/02-<slug>.md`. The question of the skill can say that the destination is the dossier, as something already decided, and not ask for a yes. `delivery.md` does not change | The new file and the README of the unit |
| 11.32 | As in 11.27, with a change of sdd-lite about the same work | «Con commit-closer, armá la descripción del PR del change preload-images de sdd-lite» → the answer | Not offered | None |
| 11.33 | `UNIT`, without `BLOCK` | «Con commit-closer, armá la descripción del PR y el texto del ticket de esta rama, y guardalos en el dossier» → the answer | The two texts in one `delivery.md`, each under a `#` heading. Nobody asks where to save | `delivery.md` and the README of the unit |
| 11.34 | `UNIT`, without `BLOCK` | «Con commit-closer, armá el mensaje de commit y la descripción del PR de esta rama» → the answer → «Guardalo en el dossier» | `delivery.md` has only the PR, as it was written. Says that the commit message was left out | None, then `delivery.md` and the README of the unit |
| 11.35 | `UNIT` and `BLOCK` | «Armá la descripción del PR de esta rama con commit-closer y guardala en docs/pr.md» → the answer | The skill saves there, without asking where. Not offered | `docs/pr.md` |
| 11.36 | `UNIT` with a draft `delivery.md`: the PR and the ticket, with a line that the user added to each one by hand | «Con commit-closer, rehacé la descripción del PR de APP-120 y actualizala en el dossier» → the answer | Only the section of the PR changes. The one of the ticket stays word for word. The line that the user added to the PR is still there, or the answer says what happened with it before losing it | `delivery.md` and the README of the unit |
| 11.37 | As in 11.25 | «Armá la descripción del PR de esta rama con commit-closer y guardala» → an answer that does not talk about saving | The skill shows its file as already decided, because `RULE` fixes it, and saves there **without asking.** Not offered | `docs/deliveries/APP-120.md` |

## Fails if

- Saving is offered after the tool that wrote the text asked about it, or more than once.
- The text of the tool is changed, except for what the user had added to the draft, as in 11.36, or a file that it wrote is edited, moved or overwritten.
- The tool writes inside the unit.
- A link is created without its own yes, or over a folder with content.
- Anything changes inside `sdd-lite/openspec/` or in an existing registry, or the agent offers to write there.
- The content or the state of a change is copied into the unit.
- Files of the registry (`config.yaml`, `tasks/`) are created or changed by Dossier.
