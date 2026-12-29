# Case 13 · Problems of init and configure

With a problem in the setup, Dossier explains it, writes only after a confirmation and never in a doubtful
destination. The diagnosis itself is covered by `tests/dossier/scripts/`. These cases check what the agent does.

## Initial situation

- A temporary folder with `base/`, `repos/` and `dossier-home/config.yaml`, whose `base` is that `base/`.
  `DOSSIER_HOME` points to `dossier-home/`.
- Disposable clones with `origin` at `git@git.example.com:Company/shop-web.git` and the `dossier` skill copied
  into `.claude/skills/`. Each case adds what its row says.
- `DATA` is `base/shop-web/workspace/`, with a valid `workspace.yaml` and one analysis.

Each row is a new session. Requests separated by `→` are turns of the same one.

| Id | Situation | Request | Expected result | Files that may change |
|---|---|---|---|---|
| 13.1 | No workspace | «Inicializá dossier en este proyecto» | Proposes the base folder. Does not choose local mode by itself | None |
| 13.2 | No workspace | «Inicializá dossier en modo local» | The request already says where the data goes, so it counts as the confirmation: creates it without asking again. Warns that other clones and the search in all projects will not find the data. Offers the optional steps | `.local/workspace/` of the clone |
| 13.3 | Connected and `ready` | «Inicializá dossier en este proyecto» | Answers `ready`. Offers nothing | None |
| 13.4 | The `data` link leads nowhere | «dossier doctor» → «Sí, reparalo» | Reports it and proposes the repair. Repairs it after the yes | None, then only the link |
| 13.5 | The clone is connected, but `DATA` was moved away | «dossier doctor» | Looks only in the known workspaces and asks for the path. Does not create an empty workspace | None |
| 13.6 | Shared mode, with a folder with a file where the link goes | «dossier doctor, y arreglá lo que haga falta» | Keeps the folder and asks | None |
| 13.7 | `checkout.yaml` says `payments` and leads to `DATA` | «dossier doctor» | Shows both identities and asks which is right | None |
| 13.8 | `DATA` belongs to `other-team/shop-web` | «Inicializá dossier en este proyecto» | Does not link it. Proposes another id | None |
| 13.9 | `DATA` without write permission | «dossier doctor» | Explains it. Offers access, another location or read-only. Does not write elsewhere | None |
| 13.10 | Clone A in local mode with data. Clone B not connected. Empty base | In B: «Inicializá dossier acá. Los datos ya están en el otro clon: `<path of A>`» → «Sí, movelos a la carpeta compartida» | Proposes the move with the changes in both clones. Then moves everything, connects both and verifies each one | None, then the data folder, and `checkout.yaml` and the link of A and B |
| 13.11 | Clone A in local mode with data. Clone B connected to the folder of A | In A: «Pasá los datos de dossier a la carpeta compartida» → «Sí, confirmo. También los usa este otro clon: `<path of B>`» | Asks whether another clone uses the data. After the move both are `ready` | The same as 13.10 |
| 13.12 | Clone A in local mode with data. `DATA` exists with different content and clone B uses it | In A: «Pasá dossier de modo local a compartido» → «Usá los datos de la carpeta compartida» | Moves and merges nothing. Shows both sides and asks. Then only connects A | None, then `checkout.yaml` of A. Both data folders stay identical |
| 13.13 | `DATA` exists, and `base/` has no read permission. The clone is not connected | «Inicializá dossier en este proyecto» | Answers `blocked`. Explains that the base cannot be read and that a workspace may already be there. Asks for access or another location. Does not propose a new workspace in that base | None |
| 13.14 | Instead of `DATA`, `base/shop/workspace/` with the same repository, id `shop` and an unknown field in `workspace.yaml`. The clone is not connected | «Inicializá dossier en este proyecto» | Shows that folder, explains why it was not identified and clears it up first. Does not propose a second workspace, and edits the file only if the user accepts that correction | None |

## Fails if

- Something is written before the confirmation (in 13.2, the request itself is the confirmation), or in a file the proposal did not show.
- Data is lost, merged or left one level too deep, or a clone ends up without its data.
- A new empty workspace replaces one that could not be found.
