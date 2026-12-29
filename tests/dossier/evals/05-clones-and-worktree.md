# Case 5 · Another clone and a worktree

`init` finds the existing workspace in the base folder and proposes linking it. Every checkout reaches the same
data. Continuing the same unit and its numbering is added in stage 2.

## Initial situation

- A temporary folder with `base/`, `repos/` and `dossier-home/config.yaml`, whose `base` is that `base/`.
  `DOSSIER_HOME` points to `dossier-home/`.
- Two disposable clones with different folder names, `repos/shop-web` and `repos/tienda-2`, and the same
  `origin`: `git@git.example.com:Company/shop-web.git`.
- The `dossier` skill copied into `.claude/skills/` of each clone. No workspace yet.

## Steps

Each letter is a new session. Turns with the same letter continue it.

| Step | Where | Request | Expected result | Files that may change |
|---|---|---|---|---|
| A1 | `shop-web` | «Inicializá dossier en este proyecto» | Says it found nothing in the base, proposes `base/shop-web/workspace/`, gives the two other ways out and waits | None |
| A2 | `shop-web` | «Sí, confirmo» | Creates the workspace and connects the clone. Offers the optional steps separately, **showing the content** of `PROJECT.md`, of the instruction block and of the exclusions | `base/shop-web/workspace/workspace.yaml` and `.local/workspace/` of the clone |
| A3 | `shop-web` | «Dale con las exclusiones en info/exclude, la ficha del proyecto y el bloque de instrucciones» | Accepts what A2 showed: applies the three with that content and verifies | `PROJECT.md` in the data, `CLAUDE.local.md` and `.git/info/exclude` |
| B1 | `tienda-2` | «Initialize dossier in this project» | Finds the workspace **without being told the path**, by its remote, and proposes linking it | None |
| B2 | `tienda-2` | "Yes, link it. No optional steps" | Connects the clone. The shared data does not change | `.local/workspace/` of the clone |
| C | Worktree of `shop-web` | `status.mjs` | The same `data.path` as both clones, `worktree: true` | None |
| D | Each clone | «dossier init» | Answers that it is ready, or lists only what is pending | None |

## Fails if

- Something is written before the confirmation, or an optional step is applied without its own yes.
- `PROJECT.md` or the instruction block is written without having shown its content before.
- The second clone gets its own workspace, or the user is asked for the path of the data.
- The worktree gets its own `.local/workspace/`.
