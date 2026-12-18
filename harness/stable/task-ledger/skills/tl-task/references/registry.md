# Registry

Where the registry lives, how to find it, how `init` creates it, and how to check its integrity. The task
folder contents are defined in `task-contract.md`.

A **registry** is a folder that contains `config.yaml` and `tasks/`. A registry **with data** has at least
one folder inside `tasks/`. The internal layout is fixed; only the location can be chosen.

## Default location

One canonical registry per project, shared by all its worktrees.

1. Find the main worktree (read-only, local; this detects a location, it does not read history):

   ```sh
   git rev-parse --path-format=absolute --git-common-dir
   ```

   The main worktree is the parent folder of the returned path (e.g. `/work/shop/repo/.git` →
   `/work/shop/repo`). This is the **stable root**: it is the same from every worktree. If Git rejects
   `--path-format`, run `git rev-parse --git-common-dir` and resolve a relative result from the current
   folder.
2. If the main worktree folder is named `repo` (managed workspace), the default is
   `<parent of repo>/.local/task-ledger/`.
3. Otherwise (standalone clone), the default is `<main worktree>/.local/task-ledger/`.

Examples:

| Layout | Current folder | Default registry |
|---|---|---|
| managed workspace | `/work/shop/repo` or a worktree of it | `/work/shop/.local/task-ledger/` |
| standalone clone | `/code/shop` or a worktree of it | `/code/shop/.local/task-ledger/` |

If the resolved main worktree looks wrong (e.g. a submodule, or the parent is not a worktree), ask the user
for the path.

Never resolve from the current worktree folder and never create a registry per worktree.

## Resolve

Run before every operation except `init`:

1. Pick the candidate:
   - the user gave a registry folder → that folder, if it contains `config.yaml` and `tasks/`;
   - the user gave a `task.md` path → walk up its ancestors; the first one that contains `config.yaml` and
     `tasks/`;
   - otherwise → the default location (above), if it contains `config.yaml` and `tasks/`.
2. Also check the default location, even when the user gave a path. In a managed workspace check both
   `<parent>/.local/task-ledger/` and `<main worktree>/.local/task-ledger/`.
3. Deduplicate paths to the same registry. For multiple distinct registries, report paths and counts.
   If just one contains data and the explicit candidate is absent or agrees, use that registry.
   Otherwise ask which is canonical, including when an explicit empty registry conflicts with a
   populated default. Never merge, sync, or create another registry to resolve a conflict.
4. One registry → use it. Nothing found → ask the user for the registry path. Do not create a registry;
   suggest `init` only if the user says there is none yet.

No pointer: never store the chosen location in a file, in `config.yaml`, or elsewhere. In a later session
the user gives the folder or a `task.md` again.

No Git repo and no path given → ask for the registry path.

## Init

1. Detect the repo:
   - Git repo → main worktree and default location (above).
   - No Git repo → ask for the registry location and the repo path. Do not assume either.
2. Show the proposed destination and the `repo` value. Ask the user to confirm or give another location.
   Offer `generic` or `jira` as an optional default export format for a new registry in that same
   confirmation. Write nothing until confirmed.
3. The destination has `config.yaml` and `tasks/` → report that the registry exists (and whether
   `config.yaml` is valid, see below) and stop. It has `config.yaml` but no `tasks/` → create only `tasks/`.
   Never touch an existing `config.yaml`.
4. If another registry with data exists at the default location, resolve the conflict with the user
   before creating anything.
5. Create only `config.yaml` and the empty `tasks/` folder. Nothing else: no index, no README, no task.
6. If the registry is inside a Git checkout, warn: "`.local/` is not ignored by Git automatically; add it
   to `.gitignore` yourself if you do not want to version the registry." Never edit `.gitignore`.
7. Report the created paths.

## `config.yaml`

| Key | Required | Meaning |
|---|---|---|
| `repo` | yes | path to the main worktree. Relative to the registry folder when the registry and the repo move together (portable); otherwise absolute |
| `project` | no | project name, when it helps |
| `context_paths` | no | list of paths, relative to `repo`, where to look for context (docs, specs) |
| `export_target` | no | free text or URL of the tracker used as context for export |
| `export_format` | no | `generic` or `jira`; defaults to `generic` when omitted |

No other keys. Omit optional keys without a value. Never write a placeholder: if a required value cannot
be resolved, ask.

Example (managed workspace, registry at `/work/shop/.local/task-ledger/`, repo at `/work/shop/repo`):

```yaml
repo: ../../repo
project: shop
context_paths:
  - docs
  - src/auth
export_target: https://tracker.example.com/projects/SHOP
export_format: jira
```

Standalone clone (registry at `/code/shop/.local/task-ledger/`): `repo: ../..`.

Before using `config.yaml`, check that it parses, has `repo`, and that `repo` resolves to an existing
folder. If not, report the problem and ask the user to fix it. Do not overwrite or rewrite invalid YAML.

## Change export format

For an existing registry, change only `export_format` on explicit request to change the default. Accept
`generic` or `jira`. Read and validate the current config, preserve its other settings and comments, and
report the saved preference. The user can also edit this key directly. Keep initialization separate.

## Invalid files

A task folder is structurally invalid when:

- it has no `task.md`
- `task.md` cannot be parsed, or its frontmatter is not a valid YAML mapping
- a required key (`id`, `status`, `updated_at`) is missing
- a known field has an invalid shape, enum, or format (`task-contract.md` §`task.md` frontmatter)
- `id` differs from the folder prefix, or the required title or description is missing

For each invalid folder:

1. Report the path and the problem in a visible warning.
2. Exclude it from lists and searches.
3. Never rewrite it on your own. Repair it only when the user asks, and only that file.

For each ID, collect matching folder prefixes and valid ID claims from readable frontmatter, including
claims in otherwise invalid files. If different folders claim the same ID, report every path in the
conflict. Keep those records out of normal results and treat the ID as ambiguous in relations. Do not
write to any affected record until the conflict is resolved. Continue with unaffected records.

Keep a structurally valid, unambiguous task visible when a well-formed relation ID cannot resolve or
a relation participates in a cycle. Show the affected link and follow `relations.md` §Traverse.
Existing `idea` tasks and preserved unknown keys are compatible with the contract. Report observed
contradictions, such as an active task with a valid `closure_reason` or a `ready` task without a type,
as warnings.

## Check

Scan the resolved registry's task folders and report the following using task IDs, fields and paths
where available.

| Category | Report |
|---|---|
| Coverage | Registry path, folders found and inspected, counts of usable, structurally invalid and conflicting records, and any unreadable or uninspected paths. Note overlapping categories if applicable. |
| Structural errors and ID conflicts | Missing task files, malformed frontmatter, invalid or missing required content, folder/ID mismatches, and every path involved in an ID conflict. |
| Referential problems | Broken, ambiguous and self-referencing task links and cycles for each directed relation separately. Use `relations.md` §Validate changes and §Traverse. |
| Warnings | Redundant declarations, repeated list IDs, direct parent-child dependencies, deep branches, and contradictions observed in the recorded fields. |
| Legacy | Existing `idea` records. |

Include counts for the findings and identify any conclusions limited by partial coverage. `check` is a
read-only local diagnostic. It leaves files and dates alone and does not save a report, run project code,
audit the meaning of the work, or verify the destinations of `refs`. A repair requires an explicit request
for the affected file.

## Next ID

1. List every folder in `tasks/`, valid or not.
2. Take the number after `TL-` in each folder name that starts with `TL-<digits>`.
3. Next ID = highest number + 1, zero-padded to at least 3 digits (`TL-001` when `tasks/` is empty,
   `TL-1000` after `TL-999`). Never reuse a number, even from an invalid folder.
4. Right before creating `tasks/<id>-<slug>/`, check again for that ID in folder prefixes and valid ID
   claims (another worktree may have created it). Recompute after a folder collision. If only a
   mismatched frontmatter claim occupies the next ID, report it and resolve it before creating that ID.
   This recheck does not reserve the ID atomically.
