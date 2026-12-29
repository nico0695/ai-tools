# installer

Source of the repo's `install.sh` (macOS, Linux, Git Bash) and `install.cmd` (Windows). Plain
JavaScript for Node >= 20: no dependencies, no build step, no `npm install`.

```bash
./install.sh                                   # interactive: Skills or Harness
./install.sh --project ~/app --all -y          # stable skills into a project, no questions
./install.sh harness --project ~/app -y        # sdd-lite into a project, then run sddl-init
./install.sh harness --project ~/app --items task-ledger -y   # task-ledger skills only
./install.sh harness --project ~/app --items dossier -y       # dossier skills only, then ask for dossier init
./install.sh harness --user                    # dossier for all your projects (or --items dossier --user)
./install.sh --status                          # what is installed and whether it is up to date
node scripts/installer/cli.js --help           # same thing without the launcher
```

`--user` alone installs skills. `dossier` is the only harness with a user scope: besides those two forms, choose
only `dossier` in the harness menu and it asks for the scope.

User options are in the [root README](../../README.md). How it is built and how a run works — pieces,
flow, states, data, adding an installer, limitations — is in [docs/installer.md](docs/installer.md).

```text
cli.js  main.js     entry: Node version check, flags, dispatch
core/               generic logic (flow, plan, file operations, manifest)
ui/                 terminal output and arrow-key menus
installers/         one module per installer (skills.js, harness.js)
types.d.ts          the installer contract
test/               unit tests
```

## Tests

```bash
cd scripts/installer
npm test
source ~/.nvm/nvm.sh && nvm exec 20 npm test    # Node 20
```
